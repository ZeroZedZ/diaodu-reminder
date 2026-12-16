import tkinter as tk
from tkinter import messagebox
from datetime import datetime

class ReminderApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("调度间隔提醒器")
        self.root.geometry("380x260")

        self.interval_min = tk.IntVar(value=30)
        self.msg_text = tk.StringVar(value="【调度提醒】请核对运力排班！")
        self.start_h = tk.IntVar(value=6)
        self.end_h = tk.IntVar(value=17)
        self.running = False
        self.timer_id = None  #保存定时器id，用于停止

        tk.Label(self.root, text="提醒间隔（分钟）：").pack(pady=3)
        tk.Entry(self.root, textvariable=self.interval_min, width=12).pack()

        tk.Label(self.root, text="提醒内容：").pack(pady=3)
        tk.Entry(self.root, textvariable=self.msg_text, width=40).pack()

        tk.Label(self.root, text="生效开始小时：").pack(pady=3)
        tk.Entry(self.root, textvariable=self.start_h, width=6).pack()

        tk.Label(self.root, text="生效结束小时：").pack(pady=3)
        tk.Entry(self.root, textvariable=self.end_h, width=6).pack()

        tk.Button(self.root, text="开始提醒", command=self.start_remind, width=12).pack(pady=4)
        tk.Button(self.root, text="停止提醒", command=self.stop_remind, width=12).pack(pady=4)

        self.root.mainloop()

    def in_time_window(self):
        now = datetime.now()
        h = now.hour
        return self.start_h.get() <= h < self.end_h.get()

    def remind_popup(self):
        win = tk.Toplevel(self.root)
        win.title("提醒通知")
        win.attributes("-topmost", True)
        win.grab_set()
        win.geometry("420x190")
        tk.Label(win, text=self.msg_text.get(), font=("微软雅黑",14), wraplength=380).pack(pady=30)
        tk.Button(win, text="确认", command=win.destroy, font=("微软雅黑",12)).pack()
        win.wait_window()

    def tick_loop(self):
        if not self.running:
            return
        # 触发提醒
        if self.in_time_window():
            self.remind_popup()
        # 设置下一轮定时
        try:
            interval_sec = int(self.interval_min.get()) * 60 *1000
        except:
            interval_sec = 30*60*1000
        self.timer_id = self.root.after(interval_sec, self.tick_loop)

    def start_remind(self):
        if not self.running:
            self.running = True
            self.tick_loop()
            messagebox.showinfo("提示", "提醒已启动，在设定时段内生效")

    def stop_remind(self):
        self.running = False
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
        messagebox.showinfo("提示", "提醒已停止")

if __name__ == "__main__":
    ReminderApp()

