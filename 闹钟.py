import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import winsound

class ReminderApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("时间段间隔提醒器")
        self.root.geometry("440x340")

        # 参数变量
        self.interval_min = tk.IntVar(value=30)

        self.start_h = tk.IntVar(value=6)
        self.start_m = tk.IntVar(value=0)

        self.end_h = tk.IntVar(value=17)
        self.end_m = tk.IntVar(value=0)

        self.msg_text = tk.StringVar(value="【调度提醒】请核对运力排班！")

        self.running = False
        self.timer_id = None

        # UI布局
        tk.Label(self.root, text="提醒间隔（分钟）").pack(pady=4)
        tk.Entry(self.root, textvariable=self.interval_min, width=12).pack()

        tk.Label(self.root, text="提醒内容").pack(pady=4)
        tk.Entry(self.root, textvariable=self.msg_text, width=45).pack()

        tk.Label(self.root, text="✅生效起始时间（时 : 分）", fg="#006600").pack(pady=4)
        frame_start = tk.Frame(self.root)
        frame_start.pack()
        tk.Entry(frame_start, textvariable=self.start_h, width=6).grid(row=0, column=0)
        tk.Label(frame_start, text="  :  ").grid(row=0, column=1)
        tk.Entry(frame_start, textvariable=self.start_m, width=6).grid(row=0, column=2)

        tk.Label(self.root, text="✅生效结束时间（时 : 分）", fg="#006600").pack(pady=4)
        frame_end = tk.Frame(self.root)
        frame_end.pack()
        tk.Entry(frame_end, textvariable=self.end_h, width=6).grid(row=0, column=0)
        tk.Label(frame_end, text="  :  ").grid(row=0, column=1)
        tk.Entry(frame_end, textvariable=self.end_m, width=6).grid(row=0, column=2)

        tk.Button(self.root, text="▶ 开始提醒", command=self.start_remind, width=14).pack(pady=6)
        tk.Button(self.root, text="■ 停止提醒", command=self.stop_remind, width=14).pack(pady=2)

        self.root.mainloop()

    # 判断当前时间是否处于 [开始时分 ~ 结束时分]
    def is_in_time_range(self):
        now = datetime.now()
        now_total = now.hour * 60 + now.minute
        start_total = self.start_h.get() * 60 + self.start_m.get()
        end_total = self.end_h.get() * 60 + self.end_m.get()
        return start_total <= now_total < end_total

    def safe_beep(self):
        try:
            winsound.Beep(750,400)
        except Exception:
            pass

    def show_remind_window(self):
        self.safe_beep()
        win = tk.Toplevel(self.root)
        win.title("⚠ 时间提醒")
        win.attributes("-topmost", True)
        win.grab_set()
        win.geometry("460x210")
        tk.Label(win, text=self.msg_text.get(), font=("微软雅黑",14), wraplength=420).pack(pady=40)
        tk.Button(win, text="确认", command=win.destroy, font=("微软雅黑",12)).pack()
        win.wait_window()

    def timer_task(self):
        if not self.running:
            return
        # 如果在时间区间，弹出提醒
        if self.is_in_time_range():
            # 弹窗用after，不阻塞主定时器
            self.root.after(0, self.show_remind_window)

        # 设置下一次执行，间隔毫秒
        try:
            interval_ms = int(self.interval_min.get()) * 60 * 1000
        except ValueError:
            interval_ms = 30 * 60 *1000

        self.timer_id = self.root.after(interval_ms, self.timer_task)

    def start_remind(self):
        if self.running:
            messagebox.showinfo("提示","提醒器已经在运行")
            return
        self.running = True
        self.timer_task()
        messagebox.showinfo("启动成功", f"已启动！\n生效时间：{self.start_h.get():02d}:{self.start_m.get():02d} — {self.end_h.get():02d}:{self.end_m.get():02d}\n间隔 {self.interval_min.get()} 分钟")

    def stop_remind(self):
        self.running = False
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        messagebox.showinfo("已停止","提醒任务已关闭")


if __name__ == "__main__":
    ReminderApp()
