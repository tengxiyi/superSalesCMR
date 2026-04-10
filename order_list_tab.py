# -*- coding: utf-8 -*-
"""
订单列表标签页
功能：展示所有订单、搜索筛选、状态管理、查看详情
"""

import tkinter as tk
from tkinter import ttk, messagebox


class OrderListTab:
    """订单列表管理标签页"""

    def __init__(self, parent, db, colors):
        self.parent = parent
        self.db = db
        self.colors = colors

        # 创建主框架
        self.frame = ttk.Frame(parent)
        self.build_ui()

    def build_ui(self):
        """构建订单列表界面"""
        # 主容器
        main_frame = tk.Frame(self.frame, bg=self.colors['light'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # ====== 顶部：标题和操作栏 ======
        header = tk.Frame(main_frame,
                         bg=self.colors['primary'],
                         relief=tk.RAISED, bd=2)
        header.pack(fill=tk.X, pady=(0, 15))

        tk.Label(header, text="📋 订单管理列表",
                font=('Microsoft YaHei UI', 16, 'bold'),
                fg='white', bg=self.colors['primary']).pack(
                side=tk.LEFT, padx=25, pady=15)

        # 统计信息显示区域
        self.stats_label = tk.Label(header,
                                   text="共 0 条记录 | 总金额: ¥0.00",
                                   font=('Microsoft YaHei UI', 11),
                                   fg='#B8D4E3',
                                   bg=self.colors['primary'])
        self.stats_label.pack(side=tk.RIGHT, padx=25)

        # ====== 搜索筛选栏 ======
        filter_frame = tk.Frame(main_frame, bg=self.colors['white'],
                               relief=tk.RAISED, bd=1)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        # 内部容器
        inner_filter = tk.Frame(filter_frame, bg=self.colors['white'])
        inner_filter.pack(fill=tk.X, padx=15, pady=12)

        # 第一行筛选条件
        row1 = tk.Frame(inner_filter, bg=self.colors['white'])
        row1.pack(fill=tk.X, pady=(0, 8))

        # 客户名称
        tk.Label(row1, text="👤 客户:",
                font=('Microsoft YaHei UI', 10),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT, padx=(0, 5))

        self.search_customer = tk.Entry(row1,
                                       font=('Microsoft YaHei UI', 10),
                                       width=15)
        self.search_customer.pack(side=tk.LEFT, ipady=4)

        # 产品名称
        tk.Label(row1, text="📦 产品:",
                font=('Microsoft YaHei UI', 10),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT, padx=(20, 5))

        self.search_product = tk.Entry(row1,
                                      font=('Microsoft YaHei UI', 10),
                                      width=15)
        self.search_product.pack(side=tk.LEFT, ipady=4)

        # 订单状态
        tk.Label(row1, text="📊 状态:",
                font=('Microsoft YaHei UI', 10),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT, padx=(20, 5))

        statuses = ['全部', '已完成', '待付款', '已发货', '已取消']
        self.status_combo = ttk.Combobox(row1,
                                        values=statuses,
                                        width=12,
                                        state='readonly')
        self.status_combo.set('全部')
        self.status_combo.pack(side=tk.LEFT)

        # 第二行：日期范围
        row2 = tk.Frame(inner_filter, bg=self.colors['white'])
        row2.pack(fill=tk.X)

        tk.Label(row2, text="📅 开始日期:",
                font=('Microsoft YaHei UI', 10),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT, padx=(0, 5))

        self.date_from = tk.Entry(row2,
                                 font=('Microsoft YaHei UI', 10),
                                 width=14)
        self.date_from.pack(side=tk.LEFT, ipady=4)
        self.date_from.insert(0, "2024-01-01")

        tk.Label(row2, text="至",
                font=('Microsoft YaHei UI', 10),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT, padx=10)

        self.date_to = tk.Entry(row2,
                               font=('Microsoft YaHei UI', 10),
                               width=14)
        self.date_to.pack(side=tk.LEFT, ipady=4)
        self.date_to.insert(0, "2099-12-31")

        # 搜索按钮
        btn_style = {'font': ('Microsoft YaHei UI', 10, 'bold'),
                    'width': 12, 'height': 1, 'relief': tk.FLAT}

        search_btn = tk.Button(row2, text="🔍 查询订单",
                              **btn_style,
                              bg=self.colors['primary'],
                              fg='white',
                              cursor='hand2',
                              command=self.search_orders)
        search_btn.pack(side=tk.LEFT, padx=20)

        reset_btn = tk.Button(row2, text="🔄 重置条件",
                             **btn_style,
                             bg='#6C757D', fg='white',
                             cursor='hand2',
                             command=self.reset_filters)
        reset_btn.pack(side=tk.LEFT, padx=5)

        # ====== 订单数据表格 ======
        table_container = tk.Frame(main_frame, bg=self.colors['white'],
                                  relief=tk.SUNKEN, bd=1)
        table_container.pack(fill=tk.BOTH, expand=True)

        # 定义表格列
        columns = ('id', 'order_no', 'order_date', 'customer_name',
                  'product_name', 'quantity', 'unit_price',
                  'total_amount', 'profit', 'status')

        self.order_tree = ttk.Treeview(table_container,
                                       columns=columns,
                                       show='headings',
                                       selectmode='browse')

        # 列配置：(列ID, 标题, 宽度, 对齐方式)
        col_config = [
            ('id', 'ID', 50, 'center'),
            ('order_no', '订单号', 150, 'center'),
            ('order_date', '日期', 100, 'center'),
            ('customer_name', '客户', 120, 'center'),
            ('product_name', '产品', 140, 'center'),
            ('quantity', '数量', 60, 'center'),
            ('unit_price', '单价(¥)', 90, 'center'),
            ('total_amount', '总额(¥)', 110, 'center'),
            ('profit', '利润(¥)', 100, 'center'),
            ('status', '状态', 85, 'center'),
        ]

        for col_id, heading, width, anchor in col_config:
            self.order_tree.heading(col_id, text=heading,
                                   command=lambda c=col_id: self.sort_by_column(c))
            self.order_tree.column(col_id, width=width, anchor=anchor)

        # 配置行高和样式
        style = ttk.Style()
        style.configure('Order.Treeview', rowheight=32)
        self.order_tree.configure(style='Order.Treeview')

        # 滚动条
        vsb = ttk.Scrollbar(table_container, orient="vertical",
                           command=self.order_tree.yview)
        hsb = ttk.Scrollbar(table_container, orient="horizontal",
                           command=self.order_tree.xview)
        self.order_tree.configure(yscrollcommand=vsb.set,
                                 xscrollcommand=hsb.set)

        self.order_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')

        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        # 绑定事件
        self.order_tree.bind('<Double-1>', lambda e: self.view_order_detail())
        self.order_tree.bind('<Button-3>', self.show_context_menu)

        # ====== 底部操作栏 ======
        bottom_bar = tk.Frame(main_frame, bg=self.colors['light'])
        bottom_bar.pack(fill=tk.X, pady=(10, 0))

        btn_frame = tk.Frame(bottom_bar, bg=self.colors['light'])
        btn_frame.pack()

        btn_style = {'font': ('Microsoft YaHei UI', 10), 'width': 13,
                    'height': 1, 'relief': tk.FLAT, 'cursor': 'hand2'}

        tk.Button(btn_frame, text="👁️ 查看详情", **btn_style,
                 bg='#17A2B8', fg='white',
                 activebackground='#138496',
                 command=self.view_order_detail).pack(side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="✅ 标记完成", **btn_style,
                 bg=self.colors['success'], fg='white',
                 activebackground='#218838',
                 command=lambda: self.change_status('已完成')).pack(
                side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="⚠️ 标记取消", **btn_style,
                 bg=self.colors['danger'], fg='white',
                 activebackground='#C82333',
                 command=lambda: self.change_status('已取消')).pack(
                side=tk.LEFT, padx=3)

        tk.Button(btn_frame, text="🗑️ 删除订单", **btn_style,
                 bg='#6C757D', fg='white',
                 activebackground='#5A6268',
                 command=self.delete_order).pack(side=tk.LEFT, padx=3)

        # 排序方向标记
        self.sort_reverse = False

        # 加载初始数据
        self.refresh_data()

    def refresh_data(self):
        """刷新订单列表"""
        # 清空现有数据
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)

        # 获取所有订单（无筛选）
        orders = self.db.get_all_orders()

        if not orders:
            self.order_tree.insert('', 'end',
                                  values=('', '暂无订单数据',
                                         '', '', '', '', '', '', '',
                                         ''))
        else:
            total_amount = 0
            total_profit = 0

            for order in orders:
                # 状态颜色标识
                status_text = order['status']
                if status_text == '已完成':
                    status_text = f"✓ {status_text}"
                elif status_text == '待付款':
                    status_text = f"⏳ {status_text}"
                elif status_text == '已发货':
                    status_text = f"🚚 {status_text}"

                profit_val = float(order.get('profit') or 0)
                profit_display = f"¥{profit_val:+,.2f}" if profit_val != 0 else "¥0.00"

                self.order_tree.insert('', 'end',
                                      values=(
                                          order['id'],
                                          order['order_no'],
                                          order['order_date'],
                                          order['customer_name'],
                                          order['product_name'],
                                          order['quantity'],
                                          f"¥{float(order['unit_price']):,.2f}",
                                          f"¥{float(order['total_amount']):,.2f}",
                                          profit_display,
                                          status_text
                                      ))

                total_amount += float(order['total_amount'] or 0)
                total_profit += profit_val

            # 更新统计信息
            count = len(orders)
            avg_amount = total_amount / count if count > 0 else 0

            stats_text = (f"共 {count} 条记录 | "
                         f"总销售额: ¥{total_amount:,.2f} | "
                         f"总利润: ¥{total_profit:,.2f} | "
                         f"均单额: ¥{avg_amount:,.2f}")

            self.stats_label.config(text=stats_text)

    def search_orders(self):
        """执行订单查询"""
        # 构建筛选条件
        filters = {}

        customer = self.search_customer.get().strip()
        if customer:
            filters['customer_name'] = customer

        product = self.search_product.get().strip()
        if product:
            filters['product_name'] = product

        date_from = self.date_from.get().strip()
        if date_from:
            filters['date_from'] = date_from

        date_to = self.date_to.get().strip()
        if date_to:
            filters['date_to'] = date_to

        status = self.status_combo.get()
        if status and status != '全部':
            filters['status'] = status

        # 执行查询
        orders = self.db.get_all_orders(filters) if filters else self.db.get_all_orders()

        # 更新表格显示
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)

        if not orders:
            self.order_tree.insert('', 'end',
                                  values=('', '未找到匹配的订单',
                                         '', '', '', '', '', '', '', ''))
        else:
            total_amount = 0

            for order in orders:
                profit_val = float(order.get('profit') or 0)
                profit_display = f"¥{profit_val:+,.2f}" if profit_val != 0 else "¥0.00"

                self.order_tree.insert('', 'end',
                                      values=(
                                          order['id'],
                                          order['order_no'],
                                          order['order_date'],
                                          order['customer_name'],
                                          order['product_name'],
                                          order['quantity'],
                                          f"¥{float(order['unit_price']):,.2f}",
                                          f"¥{float(order['total_amount']):,.2f}",
                                          profit_display,
                                          order['status']
                                      ))

                total_amount += float(order['total_amount'] or 0)

            self.stats_label.config(
                text=f"查询结果: {len(orders)} 条记录 | "
                     f"总金额: ¥{total_amount:,.2f}")

    def reset_filters(self):
        """重置筛选条件"""
        self.search_customer.delete(0, tk.END)
        self.search_product.delete(0, tk.END)
        self.status_combo.set('全部')
        self.date_from.delete(0, tk.END)
        self.date_from.insert(0, "2024-01-01")
        self.date_to.delete(0, tk.END)
        self.date_to.insert(0, "2099-12-31")

        self.refresh_data()

    def sort_by_column(self, col_id):
        """按指定列排序"""
        items = [(self.order_tree.set(item, col_id), item)
                for item in self.order_tree.get_children()]

        try:
            # 尝试数字排序
            items.sort(key=lambda t: float(t[0].replace('¥', '').replace(',', '').replace('+', '')),
                      reverse=self.sort_reverse)
        except ValueError:
            # 回退到文本排序
            items.sort(key=lambda t: t[0], reverse=self.sort_reverse)

        # 重新排列
        for index, (_, item) in enumerate(items):
            self.order_tree.move(item, '', index)

        self.sort_reverse = not self.sort_reverse

    def view_order_detail(self):
        """查看订单详情"""
        selected = self.order_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择要查看的订单！")
            return

        item = self.order_tree.item(selected[0])
        values = item['values']

        try:
            order_id = int(values[0])
            order = self.db.get_order_by_id(order_id)

            if not order:
                messagebox.showerror("错误", "未找到该订单！")
                return

            # 创建详情窗口
            detail_win = tk.Toplevel(self.frame)
            detail_win.title(f"订单详情 - {order['order_no']}")
            detail_win.geometry("500x550")
            detail_win.resizable(False, False)
            detail_win.transient(self.frame.winfo_toplevel())
            detail_win.grab_set()

            # 详情内容
            frame = tk.Frame(detail_win, bg=self.colors['white'])
            frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)

            # 标题
            tk.Label(frame, text=f"📋 订单号：{order['order_no']}",
                    font=('Microsoft YaHei UI', 14, 'bold'),
                    fg=self.colors['primary'],
                    bg=self.colors['white']).pack(anchor='w',
                                                 pady=(0, 20))

            details = [
                ("客户名称", order['customer_name']),
                ("产品名称", order['product_name']),
                ("购买数量", f"{order['quantity']} {self._get_product_unit(order['product_name'])}"),
                ("销售单价", f"¥{float(order['unit_price']):,.2f}"),
                ("成本价", f"¥{float(order.get('cost_price', 0)):,.2f}"),
                ("订单总额", f"¥{float(order['total_amount']):,.2f}",
                 True, self.colors['success']),
                ("预计利润", f"¥{float(order.get('profit', 0)):,.2f}",
                 True, self.colors['secondary']),
                ("下单日期", order['order_date']),
                ("支付方式", order.get('payment_method', '-')),
                ("订单状态", order['status']),
                ("创建时间", order.get('created_at', '-')[:19]),
            ]

            for label, value in details:
                row = tk.Frame(frame, bg=self.colors['white'])
                row.pack(fill=tk.X, pady=6)

                color = value[2] if len(value) == 3 and isinstance(value[2], str) else self.colors['dark']
                bold = value[1] if len(value) >= 3 and isinstance(value[1], bool) else False
                actual_value = str(value[0]) if isinstance(value, tuple) else str(value)

                lbl_font = ('Microsoft YaHei UI', 11, 'bold') if bold else ('Microsoft YaHei UI', 11)

                tk.Label(row, text=f"{label}:",
                        font=('Microsoft YaHei UI', 10, 'bold'),
                        fg=self.colors['dark'],
                        bg=self.colors['white']).pack(side=tk.LEFT)

                tk.Label(row, text=actual_value,
                        font=lbl_font,
                        fg=color,
                        bg=self.colors['white']).pack(side=tk.RIGHT)

            # 备注信息
            if order.get('remark'):
                remark_frame = tk.Frame(frame, bg=self.colors['light'])
                remark_frame.pack(fill=tk.X, pady=(15, 0))

                tk.Label(remark_frame, text="📝 备注：",
                        font=('Microsoft YaHei UI', 10, 'bold'),
                        fg=self.colors['dark'],
                        bg=self.colors['light']).pack(anchor='w')

                tk.Label(remark_frame, text=order['remark'],
                        font=('Microsoft YaHei UI', 10),
                        fg=self.colors['dark'],
                        bg=self.colors['light'],
                        wraplength=420, justify='left').pack(
                        anchor='w', padx=10)

            # 关闭按钮
            tk.Button(frame, text="关闭",
                     font=('Microsoft YaHei UI', 10),
                     width=15,
                     command=detail_win.destroy).pack(pady=20)

        except Exception as e:
            messagebox.showerror("错误", f"获取订单详情失败！\n\n{str(e)}")

    def _get_product_unit(self, product_name):
        """获取产品单位"""
        product = self.db.get_product_by_name(product_name)
        return product['unit'] if product else '个'

    def change_status(self, new_status):
        """修改选中订单的状态"""
        selected = self.order_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择要操作的订单！")
            return

        item = self.order_tree.item(selected[0])
        values = item['values']

        try:
            order_id = int(values[0])

            if messagebox.askyesno("确认操作",
                                  f"确定要将订单 '{values[1]}' 的状态\n"
                                  f"修改为「{new_status}」吗？"):
                success = self.db.update_order_status(order_id, new_status)
                if success:
                    messagebox.showinfo("成功",
                                       f"订单状态已更新为「{new_status}」！")
                    self.refresh_data()
                else:
                    messagebox.showerror("失败", "更新失败，请重试！")

        except ValueError:
            messagebox.showerror("错误", "无效的订单ID！")

    def delete_order(self):
        """删除选中的订单"""
        selected = self.order_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择要删除的订单！")
            return

        item = self.order_tree.item(selected[0])
        values = item['values']
        order_no = values[1]

        if messagebox.askyesno("确认删除",
                              f"确定要删除订单 {order_no} 吗？\n\n"
                              "此操作不可恢复！"):
            try:
                order_id = int(values[0])
                success = self.db.delete_order(order_id)

                if success:
                    messagebox.showinfo("成功", "订单已删除！")
                    self.refresh_data()
                else:
                    messagebox.showerror("失败", "删除失败，请重试！")

            except ValueError:
                messagebox.showerror("错误", "无效的订单ID！")

    def show_context_menu(self, event):
        """显示右键菜单"""
        # 选中点击的项
        item = self.order_tree.identify_row(event.y)
        if item:
            self.order_tree.selection_set(item)

            menu = tk.Menu(tearoff=0, font=('Microsoft YaHei UI', 10))
            menu.add_command(label="👁️ 查看详情",
                            command=self.view_order_detail)
            menu.add_command(label="✅ 标记完成",
                            command=lambda: self.change_status('已完成'))
            menu.add_separator()
            menu.add_command(label="🗑️ 删除订单",
                            command=self.delete_order)

            menu.post(event.x_root, event.y_root)
