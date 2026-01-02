import tkinter as tk
from tkinter import messagebox, ttk
import os

# 权重定义
WEIGHTS = [5.0, 3.0, 8.0, 1.0, 3.0, 3.0, 1.0]
FILE_NAME = "generate_data.txt"


class GeneralManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("武将综合胜率水平管理系统")
        self.root.geometry("700x500")
        
        self.database = {}
        self.load_from_file()

        # --- UI 布局 ---
        # 左侧列表显示
        self.list_frame = tk.Frame(root)
        self.list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(self.list_frame, text="武将列表 (名称 | 数据)").pack()
        self.tree = ttk.Treeview(self.list_frame, columns=("data"), show="tree headings")
        self.tree.heading("#0", text="武将名")
        self.tree.heading("data", text="排名数据 (地/农/22/主/忠/反/内)")
        self.tree.pack(fill=tk.BOTH, expand=True)

        # 右侧操作按钮
        self.btn_frame = tk.Frame(root)
        self.btn_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)

        tk.Button(self.btn_frame, text="新增/更新数据", command=self.add_data_window, width=15, height=2).pack(pady=5)
        tk.Button(self.btn_frame, text="重命名武将", command=self.rename_window, width=15, height=2).pack(pady=5)
        tk.Button(self.btn_frame, text="删除选中武将", command=self.delete_data, width=15, height=2).pack(pady=5)
        
        tk.Label(self.btn_frame, text="--- 算法计算 ---").pack(pady=10)
        tk.Button(self.btn_frame, text="加权倒数法", command=lambda: self.calculate(1), width=15).pack(pady=2)
        tk.Button(self.btn_frame, text="排名求合法", command=lambda: self.calculate(2), width=15).pack(pady=2)
        tk.Button(self.btn_frame, text="TOPSIS法", command=lambda: self.calculate(3), width=15).pack(pady=2)

        self.refresh_list()

    # --- 功能逻辑 ---
    def load_from_file(self):
        if os.path.exists(FILE_NAME):
            with open(FILE_NAME, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) == 8:
                        self.database[parts[0]] = [float(x) for x in parts[1:]]

    def save_to_file(self):
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            for name, ranks in self.database.items():
                f.write(f"{name} " + " ".join(map(str, [int(x) for x in ranks])) + "\n")

    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for name, ranks in self.database.items():
            self.tree.insert("", tk.END, text=name, values=(", ".join(map(str, [int(x) for x in ranks])),))

    def add_data_window(self):
        win = tk.Toplevel(self.root)
        win.title("新增/更新")
        tk.Label(win, text="名称:").grid(row=0, column=0)
        name_ent = tk.Entry(win)
        name_ent.grid(row=0, column=1)
        
        ents = []
        labels = ["地主", "农民", "22", "主", "忠", "反", "内"]
        for i, lab in enumerate(labels):
            tk.Label(win, text=f"{lab}:").grid(row=i+1, column=0)
            e = tk.Entry(win)
            e.grid(row=i+1, column=1)
            ents.append(e)

        def submit():
            name = name_ent.get().strip()
            if not name: return
            try:
                data = [float(e.get()) for e in ents]
                self.database[name] = data
                self.save_to_file()
                self.refresh_list()
                win.destroy()
                messagebox.showinfo("成功", f"{name} 更新成功！")
            except:
                messagebox.showerror("错误", "请输入有效的数字排名")
        
        tk.Button(win, text="保存", command=submit).grid(row=8, columnspan=2, pady=10)

    def rename_window(self):
        selected = self.tree.selection()
        if not selected: return
        old_name = self.tree.item(selected[0])['text']
        
        new_name = tk.simpledialog.askstring("重命名", f"将 [{old_name}] 重命名为:")
        if new_name:
            self.database[new_name] = self.database.pop(old_name)
            self.save_to_file()
            self.refresh_list()

    def delete_data(self):
        selected = self.tree.selection()
        if not selected: return
        name = self.tree.item(selected[0])['text']
        if messagebox.askyesno("确认", f"确定删除 {name} 吗？"):
            del self.database[name]
            self.save_to_file()
            self.refresh_list()

    def calculate(self, mode):
        if len(self.database) < (2 if mode == 3 else 1):
            return messagebox.showwarning("提示", "数据不足")
        
        results = []
        names = list(self.database.keys())
        data_matrix = list(self.database.values())

        if mode == 1: # WRR
            for name, ranks in self.database.items():
                score = sum(WEIGHTS[i] * (1.0/ranks[i]) for i in range(7))
                results.append((name, score))
            results.sort(key=lambda x: x[1], reverse=True)
        
        elif mode == 2: # WSR
            for name, ranks in self.database.items():
                score = sum(WEIGHTS[i] * ranks[i] for i in range(7))
                results.append((name, score))
            results.sort(key=lambda x: x[1])

        elif mode == 3: # TOPSIS
            import math
            n = len(names)
            z_p = [min(row[j] for row in data_matrix) for j in range(7)]
            z_m = [max(row[j] for row in data_matrix) for j in range(7)]
            for name, ranks in self.database.items():
                dp = math.sqrt(sum(WEIGHTS[j] * (ranks[j]-z_p[j])**2 for j in range(7)))
                dm = math.sqrt(sum(WEIGHTS[j] * (ranks[j]-z_m[j])**2 for j in range(7)))
                score = dm / (dp + dm) if (dp+dm) != 0 else 0
                results.append((name, score))
            results.sort(key=lambda x: x[1], reverse=True)

        # 弹窗显示结果
        res_win = tk.Toplevel(self.root)
        res_win.title("计算结果")
        text = tk.Text(res_win)
        text.pack()
        for i, (n, s) in enumerate(results):
            text.insert(tk.END, f"排名 {i+1}: {n} | 分数: {s:.4f}\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = GeneralManagerGUI(root)
    root.mainloop()