# -*- coding: utf-8 -*-
"""
订单录入标签页
功能：订单信息录入、自动计算、保存订单
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


class OrderTab:
    """订单录入标签页"""

    def __init__(self, parent, db, colors):
        self.parent = parent
        self.db = db
        self.colors = colors

        # 创建主框架
        self.frame = ttk.Frame(parent)
        self.build_ui()

    def build_ui(self):
        """构建订单录入界面"""
        # 主容器
        main_container = tk.Frame(self.frame, bg=self.colors['light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        # ====== 顶部标题区 ======
        header_frame = tk.Frame(main_container,
                               bg=self.colors['primary'],
                               relief=tk.RAISED, bd=2)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        tk.Label(header_frame,
                text="📝 新订单录入",
                font=('Microsoft YaHei UI', 18, 'bold'),
                fg='white', bg=self.colors['primary']).pack(
                side=tk.LEFT, padx=30, pady=18)

        tip_label = tk.Label(header_frame,
                            text="💡 提示：带 * 为必填项 | 产品需先在'产品管理'中添加",
                            font=('Microsoft YaHei UI', 10),
                            fg='#B8D4E3',
                            bg=self.colors['primary'])
        tip_label.pack(side=tk.RIGHT, padx=30)

        # ====== 中间内容区域（左右分栏）======
        content_frame = tk.Frame(main_container, bg=self.colors['light'])
        content_frame.pack(fill=tk.BOTH, expand=True)

        # ---- 左侧：订单基本信息 ----
        left_card = self._create_card(content_frame, "📋 订单基本信息", 55)

        row = 0

        # 订单号（只读）
        row, self.order_no_var = self._create_form_row(left_card, "订单号 *:", row,
                                   is_readonly=True)

        # 客户名称
        row, self.customer_entry = self._create_form_row(left_card, "客户名称 *:", row)

        # 订购日期
        row, self.date_entry = self._create_date_field(left_card, "订购日期:", row)

        # 支付方式
        row, self.payment_combo = self._create_payment_field(left_card, "支付方式:", row)

        # 订单状态
        row, self.status_combo = self._create_status_field(left_card, "订单状态:", row)

        # ---- 中间：产品信息 ----
        mid_card = self._create_card(content_frame, "📦 产品详细信息", 45)
        row = 0

        # 产品选择
        row, self.product_combo = self._create_product_select(mid_card, row)

        # 数量
        row, self.quantity_entry = self._create_quantity_field(mid_card, row)

        # 单价
        row, self.price_entry = self._create_price_field(mid_card, row)

        # 成本价（只读显示）
        row, self.cost_display = self._create_cost_display(mid_card, row)

        # 备注
        self.remark_text = self._create_remark_field(mid_card, row)

        # ---- 右侧：金额汇总面板 ----
        right_panel = tk.Frame(content_frame, bg=self.colors['white'],
                              width=320, relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_panel.pack_propagate(False)

        summary_header = tk.Frame(right_panel, bg=self.colors['secondary'])
        summary_header.pack(fill=tk.X)
        tk.Label(summary_header, text="💰 金额汇总",
                font=('Microsoft YaHei UI', 14, 'bold'),
                fg='white', bg=self.colors['secondary']).pack(pady=15)

        summary_frame = tk.Frame(right_panel, bg='#F8F9FA')
        summary_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        amount_items = [
            ("subtotal_label", "商品小计：", "¥0.00"),
            ("cost_label", "成本合计：", "¥0.00"),
            ("profit_label", "预计利润：", "¥0.00"),
            ("rate_label", "利润率：", "0.00%"),
        ]

        for var_name, label_text, default in amount_items:
            frame = tk.Frame(summary_frame, bg='#F8F9FA')
            frame.pack(fill=tk.X, pady=10)

            tk.Label(frame, text=label_text,
                    font=('Microsoft YaHei UI', 11),
                    fg=self.colors['dark'], bg='#F8F9FA').pack(side=tk.LEFT)

            label = tk.Label(frame, text=default,
                           font=('Microsoft YaHei UI', 13, 'bold'),
                           fg=self.colors['success'], bg='#F8F9FA')
            label.pack(side=tk.RIGHT)
            setattr(self, var_name, label)

        ttk.Separator(summary_frame, orient='horizontal').pack(fill=tk.X, pady=15)

        total_frame = tk.Frame(summary_frame, bg=self.colors['primary'])
        total_frame.pack(fill=tk.X, pady=5)

        tk.Label(total_frame, text="订单总额：",
                font=('Microsoft YaHei UI', 12),
                fg='white', bg=self.colors['primary']).pack(
                side=tk.LEFT, padx=10, pady=8)

        self.total_amount_label = tk.Label(total_frame, text="¥0.00",
                                         font=('Microsoft YaHei UI', 20, 'bold'),
                                         fg='#FFD700', bg=self.colors['primary'])
        self.total_amount_label.pack(side=tk.RIGHT, padx=10, pady=8)

        btn_frame = tk.Frame(right_panel, bg=self.colors['white'])
        btn_frame.pack(fill=tk.X, padx=15, pady=20)

        btn_style = {'font': ('Microsoft YaHei UI', 11, 'bold'),
                    'width': 16, 'height': 2, 'cursor': 'hand2'}

        save_btn = tk.Button(btn_frame, text="✅ 保存订单", **btn_style,
                            bg=self.colors['success'], fg='white',
                            activebackground='#218838',
                            command=self.save_order)
        save_btn.pack(fill=tk.X)

        clear_btn = tk.Button(btn_frame, text="🔄 清空表单", **btn_style,
                             bg='#6C757D', fg='white',
                             activebackground='#5A6268',
                             command=self.clear_form)
        clear_btn.pack(fill=tk.X, pady=(10, 0))

        # 绑定计算事件
        self.bind_calc_events()

        # 初始化数据
        self.init_data()

    def _create_card(self, parent, title, width_percent):
        card = tk.Frame(parent, bg=self.colors['white'],
                       relief=tk.RAISED, bd=2)
        card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        header = tk.Frame(card, bg=self.colors['primary_dark'])
        header.pack(fill=tk.X)
        tk.Label(header, text=title,
                font=('Microsoft YaHei UI', 12, 'bold'),
                fg='white', bg=self.colors['primary_dark']).pack(
                padx=15, pady=10)
        return card

    def _create_form_row(self, parent, label_text, row, is_readonly=False):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(frame, text=label_text,
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                anchor='w')

        state = 'readonly' if is_readonly else tk.NORMAL
        entry = tk.Entry(frame, font=('Microsoft YaHei UI', 11),
                        state=state, relief=tk.GROOVE, bd=2)
        entry.pack(fill=tk.X, ipady=7)

        return row + 1, entry

    def _create_date_field(self, parent, label_text, row):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(frame, text=label_text,
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')

        date_entry = tk.Entry(frame, font=('Microsoft YaHei UI', 11),
                             relief=tk.GROOVE, bd=2)
        date_entry.pack(fill=tk.X, ipady=7)
        date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))

        return row + 1, date_entry

    def _create_payment_field(self, parent, label_text, row):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(frame, text=label_text,
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')

        payment_methods = ['现金', '微信支付', '支付宝', '银行卡转账', '其他']
        combo = ttk.Combobox(frame, values=payment_methods, state='readonly',
                            font=('Microsoft YaHei UI', 11))
        combo.set('现金')
        combo.pack(fill=tk.X, ipady=5)

        return row + 1, combo

    def _create_status_field(self, parent, label_text, row):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(frame, text=label_text,
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')

        statuses = ['已完成', '待付款', '已发货', '已取消']
        combo = ttk.Combobox(frame, values=statuses, state='readonly',
                            font=('Microsoft YaHei UI', 11))
        combo.set('已完成')
        combo.pack(fill=tk.X, ipady=5)

        return row + 1, combo

    def _create_product_select(self, parent, row):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(frame, text="产品名称 *：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['danger'], bg=self.colors['white']).pack(anchor='w')

        products = self.db.get_product_names()
        combo = ttk.Combobox(frame, values=products,
                            font=('Microsoft YaHei UI', 11))
        combo.set(products[0] if products else '')
        combo.pack(fill=tk.X, ipady=5)
        combo.bind('<<ComboboxSelected>>', lambda e: self.on_product_change())

        return row + 1, combo

    def _create_quantity_field(self, parent, row):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(frame, text="购买数量 *：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['danger'], bg=self.colors['white']).pack(anchor='w')

        entry = tk.Entry(frame, font=('Microsoft YaHei UI', 11),
                        relief=tk.GROOVE, bd=2)
        entry.insert(0, "1")
        entry.pack(fill=tk.X, ipady=7)

        return row + 1, entry

    def _create_price_field(self, parent, row):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(frame, text="销售单价 (¥) *：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['danger'], bg=self.colors['white']).pack(anchor='w')

        entry = tk.Entry(frame, font=('Microsoft YaHei UI', 11),
                        relief=tk.GROOVE, bd=2)
        entry.insert(0, "0.00")
        entry.pack(fill=tk.X, ipady=7)

        return row + 1, entry

    def _create_cost_display(self, parent, row):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(frame, text="成本价 (¥)：",
                font=('Microsoft YaHei UI', 10),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')

        entry = tk.Entry(frame, font=('Microsoft YaHei UI', 11), state='readonly',
                        relief=tk.FLAT, bd=0, bg='#E9ECEF')
        entry.insert(0, "¥0.00")
        entry.pack(fill=tk.X, ipady=5)

        return row + 1, entry

    def _create_remark_field(self, parent, row):
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(8, 20))

        tk.Label(frame, text="备注信息：",
                font=('Microsoft YaHei UI', 10),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')

        text = tk.Text(frame, height=4, font=('Microsoft YaHei UI', 10),
                      wrap=tk.WORD, relief=tk.GROOVE, bd=2)
        text.pack(fill=tk.X)
        return text

    def init_data(self):
        order_no = self.db.generate_order_no()
        self.order_no_var.config(state=tk.NORMAL)
        self.order_no_var.delete(0, tk.END)
        self.order_no_var.insert(0, order_no)
        self.order_no_var.config(state='readonly')
        
        # 初始化默认币种
        self._current_currency = 'USD'
        
        self.update_amount_display()

    def bind_calc_events(self):
        self.quantity_entry.bind('<KeyRelease>', lambda e: self.calculate_amount())
        self.price_entry.bind('<KeyRelease>', lambda e: self.calculate_amount())

    def on_product_change(self):
        product_name = self.product_combo.get().strip()
        if product_name:
            product_info = self.db.get_product_by_name(product_name)
            if product_info:
                # 显示成本价
                self.cost_display.config(state=tk.NORMAL)
                self.cost_display.delete(0, tk.END)
                self.cost_display.insert(0,
                    f"¥{product_info['cost_price']:.2f}")
                self.cost_display.config(state='readonly')

                # 根据币种自动填充销售单价
                currency = product_info.get('price_currency', 'USD')
                try:
                    current_price = float(self.price_entry.get() or 0)
                    if current_price == 0:
                        if currency == 'CNY':
                            # 人民币计价，使用CNY销售价格
                            price_val = product_info.get(
                                'sales_price_cny',
                                product_info['cost_price'] * 7.0)
                            self.price_entry.delete(0, tk.END)
                            self.price_entry.insert(0, f"{price_val:.2f}")
                            # 更新标签显示为¥
                            for child in self.price_entry.master.winfo_children():
                                if isinstance(child, tk.Label):
                                    child.config(text=f"销售单价 (¥) *：")
                        else:
                            # 美金计价
                            markup = product_info.get(
                                'sales_price_usd',
                                product_info['cost_price'] * 1.3)
                            self.price_entry.delete(0, tk.END)
                            self.price_entry.insert(0, f"{markup:.2f}")
                except ValueError:
                    pass

                # 存储当前币种信息供后续使用（用于显示）
                self._current_currency = currency

        self.calculate_amount()

    def calculate_amount(self):
        try:
            qty = int(self.quantity_entry.get() or 1)
            unit_price = float(self.price_entry.get() or 0)
            cost_str = self.cost_display.get().replace('¥', '')
            cost_price = float(cost_str or 0)

            subtotal = qty * unit_price
            total_cost = qty * cost_price
            profit = subtotal - total_cost
            profit_rate = ((profit / subtotal) * 100) if subtotal > 0 else 0

            self.subtotal_label.config(text=f"¥{subtotal:,.2f}")
            self.cost_label.config(text=f"¥{total_cost:,.2f}")

            color = self.colors['success'] if profit >= 0 else self.colors['danger']
            self.profit_label.config(text=f"¥{profit:,.2f}", fg=color)
            self.rate_label.config(text=f"{profit_rate:.1f}%", fg=color)
            self.total_amount_label.config(text=f"¥{subtotal:,.2f}")
        except ValueError:
            pass

    def update_amount_display(self):
        if hasattr(self, 'quantity_entry'):
            self.calculate_amount()

    def save_order(self):
        customer_name = self.customer_entry.get().strip()
        product_name = self.product_combo.get().strip()

        if not customer_name:
            messagebox.showerror("验证失败", "请填写客户名称！")
            self.customer_entry.focus()
            return

        if not product_name:
            messagebox.showerror("验证失败",
                                "请选择产品！\n\n提示：请先在'产品管理'标签页中添加产品。")
            self.product_combo.focus()
            return

        try:
            qty = int(self.quantity_entry.get())
            if qty <= 0:
                raise ValueError("数量必须大于0")
        except ValueError as e:
            messagebox.showerror("验证失败", f"无效的数量！\n{str(e)}")
            self.quantity_entry.focus()
            return

        try:
            unit_price = float(self.price_entry.get())
            if unit_price < 0:
                raise ValueError("单价不能为负数")
        except ValueError as e:
            messagebox.showerror("验证失败", f"无效的单价格式！\n{str(e)}")
            self.price_entry.focus()
            return

        order_data = {
            'order_no': self.order_no_var.get(),
            'customer_name': customer_name,
            'product_name': product_name,
            'quantity': qty,
            'unit_price': unit_price,
            'order_date': self.date_entry.get(),
            'status': self.status_combo.get(),
            'payment_method': self.payment_combo.get(),
            'remark': self.remark_text.get('1.0', tk.END).strip()
        }

        success, msg = self.db.add_order(order_data)

        if success:
            messagebox.showinfo("✅ 订单保存成功",
                               f"\n📋 订单号：{order_data['order_no']}\n"
                               f"👤 客户：{customer_name}\n"
                               f"📦 产品：{product_name}\n"
                               f"💰 金额：¥{qty * unit_price:,.2f}\n\n{msg}")
            self.clear_form()
        else:
            messagebox.showerror("❌ 保存失败", msg)

    def clear_form(self):
        self.customer_entry.delete(0, tk.END)

        today = datetime.now().strftime('%Y-%m-%d')
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, today)

        self.quantity_entry.delete(0, tk.END)
        self.quantity_entry.insert(0, "1")

        self.price_entry.delete(0, tk.END)
        self.price_entry.insert(0, "0.00")

        self.cost_display.config(state=tk.NORMAL)
        self.cost_display.delete(0, tk.END)
        self.cost_display.insert(0, "¥0.00")
        self.cost_display.config(state='readonly')

        products = self.db.get_product_names()
        self.product_combo.configure(values=products)
        self.product_combo.set(products[0] if products else '')

        self.payment_combo.set('现金')
        self.status_combo.set('已完成')

        self.remark_text.delete('1.0', tk.END)

        new_order_no = self.db.generate_order_no()
        self.order_no_var.config(state=tk.NORMAL)
        self.order_no_var.delete(0, tk.END)
        self.order_no_var.insert(0, new_order_no)
        self.order_no_var.config(state='readonly')

        self.calculate_amount()
        self.customer_entry.focus()

    def refresh_data(self):
        products = self.db.get_product_names()
        if hasattr(self, 'product_combo'):
            self.product_combo.configure(values=products)
