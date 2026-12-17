import tkinter as tk
from tkinter import messagebox
from datetime import datetime, timedelta
import winsound


class ReminderApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("调度提醒器")
        self.root.geometry("520x440")
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_main)

        self.interval_min = tk.IntVar(value=30)

        self.first_h = tk.IntVar(value=6)
        self.first_m = tk.IntVar(value=0)

        self.start_h = tk.IntVar(value=6)
        self.start_m = tk.IntVar(value=0)
        self.end_h = tk.IntVar(value=17)
        self.end_m = tk.IntVar(value=0)

        self.msg_text = tk.StringVar(value="【调度提醒】请核对运力排班！")
        self.countdown_text = tk.StringVar(value="未启动提醒")
        self.is_topmost = False

        self.running = False
        self.timer_id = None
        self.next_remind_time = None
        self.countdown_refresh_id = None

        # UI
        tk.Label(self.root, text="⏱ 提醒间隔（分钟）").pack(pady=3)
        tk.Entry(self.root, textvariable=self.interval_min, width=14).pack()

        tk.Label(self.root, text="⏰ 首次提醒时间（时 : 分）", fg="#8b0000").pack(pady=3)
        frame_first = tk.Frame(self.root)
        frame_first.pack()
        tk.Entry(frame_first, textvariable=self.first_h, width=6).grid(row=0, column=0)
        tk.Label(frame_first, text=" : ").grid(row=0, column=1)
        tk.Entry(frame_first, textvariable=self.first_m, width=6).grid(row=0, column=2)

        tk.Label(self.root, text="✅ 生效起始时间（时 : 分）").pack(pady=3)
        frame_s = tk.Frame(self.root)
        frame_s.pack()
        tk.Entry(frame_s, textvariable=self.start_h, width=6).grid(row=0, column=0)
        tk.Label(frame_s, text=" : ").grid(row=0, column=1)
        tk.Entry(frame_s, textvariable=self.start_m, width=6).grid(row=0, column=2)

        tk.Label(self.root, text="✅ 生效结束时间（时 : 分）").pack(pady=3)
        frame_e = tk.Frame(self.root)
        frame_e.pack()
        tk.Entry(frame_e, textvariable=self.end_h, width=6).grid(row=0, column=0)
        tk.Label(frame_e, text=" : ").grid(row=0, column=1)
        tk.Entry(frame_e, textvariable=self.end_m, width=6).grid(row=0, column=2)

        tk.Label(self.root, text="📢 提醒文字").pack(pady=3)
        tk.Entry(self.root, textvariable=self.msg_text, width=52).pack()

        tk.Label(self.root, text="⏳ 距离下次提醒：", font=("微软雅黑",12)).pack(pady=(8,2))
        tk.Label(self.root, textvariable=self.countdown_text, font=("微软雅黑",14,"bold"), fg="#0066bb").pack(pady=2)

        frame_btn = tk.Frame(self.root)
        frame_btn.pack(pady=6)
        tk.Button(frame_btn, text="▶ 开始提醒", command=self.start_remind, width=13).grid(row=0,column=0,padx=3)
        tk.Button(frame_btn, text="■ 停止提醒", command=self.stop_remind, width=13).grid(row=0,column=1,padx=3)
        tk.Button(frame_btn, text="📌 切换置顶", command=self.toggle_topmost, width=13).grid(row=0,column=2,padx=3)

        self.root.mainloop()

    def time_to_dt(self, h, m):
        now = datetime.now()
        return datetime(now.year, now.month, now.day, h, m, 0)

    def is_in_range(self, dt: datetime):
        total = dt.hour * 60 + dt.minute
        s = self.start_h.get() * 60 + self.start_m.get()
        e = self.end_h.get() * 60 + self.end_m.get()
        return s <= total < e

    def safe_beep(self):
        try:
            winsound.Beep(900, 500)
        except:
            pass

    def log_remind(self, txt):
        with open("remind_log.txt", "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {txt}\n")

    def show_popup(self):
        self.safe_beep()
        win = tk.Toplevel(self.root)
        win.title("⚠ 提醒")
        win.attributes("-topmost", True)
        win.grab_set()
        win.geometry("500x220")
        win.configure(bg="#bb0000")
        tk.Label(
            win,
            text=self.msg_text.get(),
            font=("微软雅黑", 16, "bold"),
            fg="white",
            bg="#bb0000",
            wraplength=460
        ).pack(pady=45)
        tk.Button(win, text="确认", command=win.destroy, font=("微软雅黑",13)).pack()
        win.wait_window()
        self.log_remind(self.msg_text.get())

    def calc_next(self):
        first = self.time_to_dt(self.first_h.get(), self.first_m.get())
        now = datetime.now()
        if first > now:
            self.next_remind_time = first
        else:
            delta = timedelta(minutes=self.interval_min.get())
            base = first
            while base <= now:
                base += delta
            self.next_remind_time = base

    def update_countdown(self):
        if not self.running or self.next_remind_time is None:
            self.countdown_text.set("未启动提醒")
            return
        now = datetime.now()
        diff = self.next_remind_time - now
        if diff.total_seconds() < 0:
            self.countdown_text.set("即将提醒")
        else:
            h = diff.seconds // 3600
            m = (diff.seconds % 3600) // 60
            s = diff.seconds % 60
            self.countdown_text.set(f"{h:02d}:{m:02d}:{s:02d}")
        self.countdown_refresh_id = self.root.after(1000, self.update_countdown)

    def timer_check(self):
        if not self.running:
            return
        now = datetime.now()
        if self.next_remind_time <= now:
            if self.is_in_range(now):
                self.root.after(0, self.show_popup)
            self.next_remind_time += timedelta(minutes=self.interval_min.get())
        self.timer_id = self.root.after(1000, self.timer_check)

    def start_remind(self):
        if self.running:
            messagebox.showinfo("提示", "提醒已经在运行")
            return
        self.calc_next()
        self.running = True
        self.update_countdown()
        self.timer_check()
        messagebox.showinfo(
            "启动成功",
            f"首次提醒：{self.next_remind_time.strftime('%H:%M')}\n间隔：{self.interval_min.get()} 分钟\n生效区间：{self.start_h.get():02d}:{self.start_m.get():02d} ~ {self.end_h.get():02d}:{self.end_m.get():02d}"
        )

    def stop_remind(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        if self.countdown_refresh_id:
            self.root.after_cancel(self.countdown_refresh_id)
            self.countdown_refresh_id = None
        self.countdown_text.set("未启动提醒")
        messagebox.showinfo("已停止", "提醒任务关闭")

    def toggle_topmost(self):
        self.is_topmost = not self.is_topmost
        self.root.attributes("-topmost", self.is_topmost)

    def quit_app(self):
        self.running = False
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
        if self.countdown_refresh_id:
            self.root.after_cancel(self.countdown_refresh_id)
        self.root.destroy()

    def on_close_main(self):
        ans = messagebox.askyesno("确认退出", "确定要关闭调度提醒器吗？")
        if ans:
            self.quit_app()


if __name__ == "__main__":
    ReminderApp()
