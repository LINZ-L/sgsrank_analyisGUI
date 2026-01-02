import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
import os
import math

# 权重定义
WEIGHTS = [5.0, 3.0, 8.0, 1.0, 3.0, 3.0, 1.0]
FILE_NAME = "generals_data.txt"

class GeneralManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("武将综合水平管理系统")
        self.root.geometry("800x500")
        
        self.database = {}
        self.load_from_file()

        # --- UI 布局 ---
        self.list_frame = tk.Frame(root)
        self.list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(self.list_frame, text="提示：双击武将名即可重命名", fg="gray").pack()
        
        # 表格设置
        self.tree = ttk.Treeview(self.list_frame, columns=("data"), show="tree headings")
        self.tree.heading("#0", text="武将名")
        self.tree.heading("data", text="排名数据 (地/农/22/主/忠/反/内)")
        self.tree.column("#0", width=150)
        self.tree.column("data", width=350)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # 绑定双击事件
        self.tree.bind("<Double-1>", self.on_double_click)

        # 右侧操作按钮
        self.btn_frame = tk.Frame(root)
        self.btn_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)

        tk.Button(self.btn_frame, text="新增/更新数据", command=self.add_data_window, width=15, height=2, bg="#e1f5fe").pack(pady=5)
        tk.Button(self.btn_frame, text="删除选中武将", command=self.delete_data, width=15, height=2, bg="#ffebee").pack(pady=5)
        
        tk.Label(self.btn_frame, text="--- 算法计算 ---").pack(pady=10)
        tk.Button(self.btn_frame, text="加权倒数法", command=lambda: self.calculate(1), width=15).pack(pady=2)
        tk.Button(self.btn_frame, text="排名求合法", command=lambda: self.calculate(2), width=15).pack(pady=2)
        tk.Button(self.btn_frame, text="TOPSIS法", command=lambda: self.calculate(3), width=15).pack(pady=2)
        tk.Button(self.btn_frame, text="自定义算法（待开发）", command=self.refresh_list, width=15).pack(pady=20)

        self.refresh_list()

    # --- 核心逻辑：双击重命名 ---
    def on_double_click(self, event):
        # 识别双击的条目
        item_id = self.tree.identify_row(event.y)
        column = self.tree.identify_column(event.x)

        # 只有点击第一列（武将名列 #0）才触发重命名
        if item_id and column == "#0":
            old_name = self.tree.item(item_id)['text']
            
            # 弹出简单对话框进行修改
            new_name = simpledialog.askstring("重命名", f"将 [{old_name}] 重命名为:", initialvalue=old_name)
            
            if new_name and new_name != old_name:
                if new_name in self.database:
                    messagebox.showerror("错误", "该名称已存在！")
                else:
                    # 替换键值对
                    self.database[new_name] = self.database.pop(old_name)
                    self.save_to_file()
                    self.refresh_list()

    def load_from_file(self):
        if os.path.exists(FILE_NAME):
            try:
                with open(FILE_NAME, "r", encoding="utf-8") as f:
                    for line in f:
                        parts = line.split()
                        if len(parts) == 8:
                            self.database[parts[0]] = [float(x) for x in parts[1:]]
            except Exception as e:
                print(f"加载出错: {e}")

    def save_to_file(self):
        with open(FILE_NAME, "w", encoding="utf-8") as f:
            for name, ranks in self.database.items():
                f.write(f"{name} " + " ".join(map(str, [int(x) for x in ranks])) + "\n")

    def refresh_list(self):
        # 清空并重新载入
        for item in self.tree.get_children():
            self.tree.delete(item)
        # 按名称排序显示
        for name in sorted(self.database.keys()):
            ranks = self.database[name]
            self.tree.insert("", tk.END, text=name, values=(", ".join(map(str, [int(x) for x in ranks])),))

    def add_data_window(self):
        win = tk.Toplevel(self.root)
        win.title("新增/更新武将")
        win.geometry("450x350")  # 设置窗口宽度为450，高度为350
        
        fields = ["武将名称", "地主排名", "农民排名", "22排名", "主公排名", "忠臣排名", "反贼排名", "内奸排名"]
        entries = {}

        for i, field in enumerate(fields):
            tk.Label(win, text=f"{field}:").grid(row=i, column=0, padx=10, pady=5, sticky="e")
            ent = tk.Entry(win, width=30)  # 增加输入框宽度为30
            ent.grid(row=i, column=1, padx=10, pady=5, sticky="w")
            entries[field] = ent

        def submit():
            try:
                name = entries["武将名称"].get().strip()
                if not name: raise ValueError("名称不能为空")
                
                # 提取其余7项数据
                data = [float(entries[f].get()) for f in fields[1:]]
                
                self.database[name] = data
                self.save_to_file()
                self.refresh_list()
                win.destroy()
                messagebox.showinfo("成功", f"武将 {name} 数据已保存")
            except ValueError as e:
                messagebox.showerror("输入错误", f"请检查输入格式是否正确（正整数）\n错误详情: {e}")

        tk.Button(win, text="确 定 提 交", command=submit, bg="#4caf50", fg="white").grid(row=9, columnspan=2, pady=15)

    def delete_data(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先在左侧列表选中一个武将")
            return
        
        name = self.tree.item(selected[0])['text']
        if messagebox.askyesno("二次确认", f"确定要永久删除武将 [{name}] 吗？"):
            del self.database[name]
            self.save_to_file()
            self.refresh_list()

    def calculate(self, mode):
        if not self.database:
            return messagebox.showwarning("提示", "数据库中没有数据")
        
        names = list(self.database.keys())
        data_matrix = list(self.database.values())
        results = []

        if mode == 1: # WRR (越高越好)
            for name, ranks in self.database.items():
                score = sum(WEIGHTS[i] * (1.0/max(1, ranks[i])) for i in range(7))
                results.append((name, score))
            results.sort(key=lambda x: x[1], reverse=True)
            title = "加权平均倒数法 (看重长板)"
        
        elif mode == 2: # WSR (越低越好)
            for name, ranks in self.database.items():
                score = sum(WEIGHTS[i] * ranks[i] for i in range(7))
                results.append((name, score))
            results.sort(key=lambda x: x[1])
            title = "加权排名求和法 (看重综合)"

        elif mode == 3: # TOPSIS (越高越好)
            if len(names) < 2:
                return messagebox.showwarning("提示", "TOPSIS需要至少2个武将进行对比")
            n = len(names)
            z_p = [min(row[j] for row in data_matrix) for j in range(7)]
            z_m = [max(row[j] for row in data_matrix) for j in range(7)]
            for name, ranks in self.database.items():
                dp = math.sqrt(sum(WEIGHTS[j] * (ranks[j]-z_p[j])**2 for j in range(7)))
                dm = math.sqrt(sum(WEIGHTS[j] * (ranks[j]-z_m[j])**2 for j in range(7)))
                score = dm / (dp + dm) if (dp+dm) != 0 else 0
                results.append((name, score))
            results.sort(key=lambda x: x[1], reverse=True)
            title = "TOPSIS算法 (综合实力距离)"

        # 结果弹窗
        res_win = tk.Toplevel(self.root)
        res_win.title(title)
        res_win.geometry("400x400")
        
        cols = ("rank", "name", "score")
        res_tree = ttk.Treeview(res_win, columns=cols, show="headings")
        res_tree.heading("rank", text="排名")
        res_tree.heading("name", text="武将名")
        res_tree.heading("score", text="综合得分")
        res_tree.column("rank", width=50)
        res_tree.pack(fill=tk.BOTH, expand=True)

        for i, (n, s) in enumerate(results):
            res_tree.insert("", tk.END, values=(i+1, n, f"{s:.4f}"))

if __name__ == "__main__":
    root = tk.Tk()
    # 设置系统默认字体美化
    default_font = ("Microsoft YaHei", 10)
    root.option_add("*Font", default_font)
    app = GeneralManagerGUI(root)
    root.mainloop()
