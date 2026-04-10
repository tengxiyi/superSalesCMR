# -*- coding: utf-8 -*-
"""
产品管理标签页
功能：产品列表展示、添加/编辑/删除产品、完整字段管理
支持：中英文名称、图片上传预览、多币种价格、球体尺寸、地图类型等
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import shutil


class ProductTab:
    """产品管理标签页"""

    # 常量定义
    SPHERE_SIZES = ['8cm', '10cm', '10.6cm', '14cm', '15.3cm', '16cm',
                    '17cm', '18cm', '20cm', '22.8cm', '25cm', '30cm', '32cm', '50cm']
    MAP_TYPES = ['政区', '地形', '政区地形', '线框']
    SURFACE_TYPES = ['哑面', '光面']
    LIGHT_TYPES = ['充电灯', '插电灯', '无灯']
    ASSEMBLY_FORMS = ['组装', '拆装']
    YES_NO_OPTIONS = ['是', '否']
    INNER_CARD_OPTIONS = ['需要', '不需要']
    CURRENCY_OPTIONS = [('USD', '美金 $'), ('CNY', '人民币 ¥')]

    def __init__(self, parent, db, colors):
        self.parent = parent
        self.db = db
        self.colors = colors
        self.selected_product_id = None

        # 图片存储目录
        self.image_dir = os.path.join(os.path.dirname(
            os.path.dirname(__file__)), 'product_images')
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)

        # 创建主框架（初始隐藏）
        self.frame = tk.Frame(parent)
        self.build_ui()

    def build_ui(self):
        """构建界面布局"""
        # ====== 左侧：产品列表区域 ======
        left_frame = tk.Frame(self.frame, bg=self.colors['light'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True,
                       padx=(10, 5), pady=10)

        # 标题栏
        header = tk.Frame(left_frame, bg=self.colors['white'],
                         relief=tk.RAISED, bd=1)
        header.pack(fill=tk.X, pady=(0, 10))

        tk.Label(header, text="📦 产品管理列表",
                font=('Microsoft YaHei UI', 14, 'bold'),
                fg=self.colors['primary'], bg=self.colors['white']).pack(
                side=tk.LEFT, padx=15, pady=12)

        # 搜索框
        search_frame = tk.Frame(header, bg=self.colors['white'])
        search_frame.pack(side=tk.RIGHT, padx=15)

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                               font=('Microsoft YaHei UI', 10),
                               width=20)
        search_entry.pack(side=tk.LEFT, ipady=6)
        search_entry.bind('<Return>', lambda e: self.search_products())

        btn_search = tk.Button(search_frame, text="🔍",
                              font=('Microsoft YaHei UI', 10),
                              command=self.search_products,
                              bg=self.colors['primary'], fg='white',
                              width=3, relief=tk.FLAT)
        btn_search.pack(side=tk.LEFT, padx=5)

        # 产品表格（Treeview）- 完整字段+图片预览列
        table_frame = tk.Frame(left_frame, bg=self.colors['white'],
                              relief=tk.SUNKEN, bd=1)
        table_frame.pack(fill=tk.BOTH, expand=True)

        # 列定义：第0列为 tree column（显示缩略图），其余为数据列
        columns = (
            'id', 'name_cn', 'name_en', 'category',
            'cost_price', 'currency', 'sales_price',
            'sphere_size', 'map_type', 'map_lang', 'map_approval',
            'surface', 'light', 'assembly', 'pp_bag',
            'color_box', 'inner_card', 'outer_box', 'ob_qty'
        )

        self.product_tree = ttk.Treeview(table_frame,
                                         columns=columns,
                                         show=('tree', 'headings'),  # 显示tree列(图片)+heading列
                                         selectmode='browse')

        # 配置 tree column（第0列 = 图片缩略图）
        self.product_tree.column('#0', width=55, minwidth=45, anchor='center',
                                 stretch=False)  # 不拉伸，固定宽度
        self.product_tree.heading('#0', text='图片')

        # 数据列配置
        col_config = [
            ('id',           'ID',           40),
            ('name_cn',      '中文品名',     110),
            ('name_en',      '英文品名',     100),
            ('category',     '分类',          70),
            ('cost_price',   '成本价(¥)',     75),
            ('currency',     '币种',          50),
            ('sales_price',  '销售价',        85),
            ('sphere_size',  '尺寸',          65),
            ('map_type',     '地图类型',       65),
            ('map_lang',     '地图语言',       70),
            ('map_approval', '审图号',         80),
            ('surface',      '表面类型',       60),
            ('light',        '灯光',          60),
            ('assembly',     '组装形式',       60),
            ('pp_bag',       'PP袋',          50),
            ('color_box',    '彩盒',          50),
            ('inner_card',   '内卡',          50),
            ('outer_box',    '外箱',          50),
            ('ob_qty',       '外箱装几套',     72),
        ]

        for col_id, heading, width in col_config:
            self.product_tree.heading(col_id, text=heading)
            self.product_tree.column(col_id, width=width, minwidth=35,
                                     anchor='center', stretch=False)  # 所有列不自动拉伸

        style = ttk.Style()
        style.configure('Product.Treeview', rowheight=48)  # 增大行高以容纳缩略图
        self.product_tree.configure(style='Product.Treeview')

        # 滚动条
        vsb = ttk.Scrollbar(table_frame, orient="vertical",
                           command=self.product_tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal",
                           command=self.product_tree.xview)
        self.product_tree.configure(yscrollcommand=vsb.set,
                                   xscrollcommand=hsb.set)

        self.product_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')

        table_frame.grid_rowconfigure(0, weight=1)
        # 关键修复：不给column 0设置weight，防止Treeview自动拉伸压缩所有列
        # 这样总列宽超出可视区域时，横向滚动条才会生效

        # 存储缩略图引用防止被GC回收
        self._thumb_refs = {}  # {item_id: photo_image}

        self.product_tree.bind('<<TreeviewSelect>>',
                             lambda e: self.on_product_select())
        self.product_tree.bind('<Double-1>', lambda e: self.edit_product())

        # 操作按钮栏
        btn_frame = tk.Frame(left_frame, bg=self.colors['light'])
        btn_frame.pack(fill=tk.X, pady=10)

        btn_style = {'font': ('Microsoft YaHei UI', 10), 'width': 12,
                    'height': 1, 'relief': tk.FLAT, 'cursor': 'hand2'}

        tk.Button(btn_frame, text="➕ 新增产品", **btn_style,
                 bg=self.colors['success'], fg='white',
                 activebackground='#218838',
                 command=self.add_product).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="✏️ 编辑", **btn_style,
                 bg='#17A2B8', fg='white',
                 activebackground='#138496',
                 command=self.edit_product).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="🗑️ 删除", **btn_style,
                 bg=self.colors['danger'], fg='white',
                 activebackground='#C82333',
                 command=self.delete_product).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="🔄 刷新", **btn_style,
                 bg='#6C757D', fg='white',
                 activebackground='#5A6268',
                 command=self.refresh_data).pack(side=tk.RIGHT, padx=5)

        # ====== 右侧：编辑面板（带滚动条）====== 
        right_container = tk.Frame(self.frame, bg=self.colors['white'],
                                   width=490)
        right_container.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 10), pady=10)
        right_container.pack_propagate(False)

        # 可滚动画布
        canvas = tk.Canvas(right_container, bg=self.colors['white'],
                          highlightthickness=0)
        scrollbar = ttk.Scrollbar(right_container, orient="vertical",
                                  command=canvas.yview)
        right_frame = tk.Frame(canvas, bg=self.colors['white'])

        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        canvas.create_window((0, 0), window=right_frame, anchor='nw')

        def on_canvas_configure(event):
            canvas.itemconfig(canvas.find_all()[0] if canvas.find_all() else 0,
                             width=event.width)
        canvas.bind('<Configure>', on_canvas_configure)
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        right_frame.bind('<Configure>', on_frame_configure)

        # 绑定鼠标滚轮
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # ---- 面板标题 ----
        panel_header = tk.Frame(right_frame, bg=self.colors['primary'])
        panel_header.pack(fill=tk.X)

        tk.Label(panel_header, text="📦 产品信息设置",
                font=('Microsoft YaHei UI', 13, 'bold'),
                fg='white', bg=self.colors['primary']).pack(pady=15)

        self.form_title_label = tk.Label(right_frame,
                                        text="新增产品 / 编辑产品",
                                        font=('Microsoft YaHei UI', 11),
                                        fg=self.colors['dark'],
                                        bg=self.colors['white'])
        self.form_title_label.pack(pady=12)

        form_frame = tk.Frame(right_frame, bg=self.colors['white'])
        form_frame.pack(fill=tk.X, padx=15)

        # === 基本信息区 ===
        sec1 = self._create_section(form_frame, "基本信息")
        
        # 中文产品名称
        self.name_cn_var = self._create_input_field(sec1, "中文产品名称 *", 0)
        
        # 英文产品名称  
        self.name_en_var = self._create_input_field(sec1, "英文产品名称", 1)
        
        # 产品图片（可上传预览）
        img_row = tk.Frame(sec1, bg=self.colors['white'])
        img_row.pack(fill=tk.X, pady=8)
        tk.Label(img_row, text="产品图片：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')
        
        img_btn_row = tk.Frame(sec1, bg=self.colors['white'])
        img_btn_row.pack(fill=tk.X)
        
        # 左侧：缩略图预览区域
        self.product_img_thumb = tk.Label(img_btn_row, text="[未上传]",
                                          font=('Microsoft YaHei UI', 9),
                                          fg='#999', bg='#F8F8F8',
                                          relief=tk.SUNKEN,
                                          width=14, height=6)
        self.product_img_thumb.pack(side=tk.LEFT, padx=(0, 5))
        
        # 右侧：操作按钮区
        img_op_frame = tk.Frame(img_btn_row, bg=self.colors['white'])
        img_op_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.product_img_path = tk.StringVar()
        self.product_img_label = tk.Label(img_op_frame, text="未选择文件",
                                          font=('Microsoft YaHei UI', 9),
                                          fg='#666', bg=self.colors['white'])
        self.product_img_label.pack(anchor='w', pady=(0,3))
        
        btn_r1 = tk.Frame(img_op_frame, bg=self.colors['white'])
        btn_r1.pack(fill=tk.X)
        tk.Button(btn_r1, text="📷 上传图片",
                 font=('Microsoft YaHei UI', 9),
                 command=lambda: self._upload_image('product')).pack(
                 side=tk.LEFT, padx=(0, 4))
        tk.Button(btn_r1, text="👁️ 预览",
                 font=('Microsoft YaHei UI', 9),
                 command=lambda: self._preview_image('product')).pack(
                 side=tk.LEFT, padx=2)

        # === 价格信息区 ===
        sec2 = self._create_section(form_frame, "价格与币种")
        
        # 成本价
        self.cost_price_var = self._create_input_field(
            sec2, "成本价 (¥) *", 0, is_number=True, default_val="0.00")
        
        # 币种选择 + 销售价格
        curr_row = tk.Frame(sec2, bg=self.colors['white'])
        curr_row.pack(fill=tk.X, pady=8)
        
        tk.Label(curr_row, text="销售价格：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')
        
        price_sub_row = tk.Frame(curr_row, bg=self.colors['white'])
        price_sub_row.pack(fill=tk.X)
        
        tk.Label(price_sub_row, text="币种:",
                font=('Microsoft YaHei UI', 9),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT)
        
        self.currency_combo = ttk.Combobox(
            price_sub_row, values=[c[0] for c in self.CURRENCY_OPTIONS],
            state='readonly', font=('Microsoft YaHei UI', 10), width=7)
        self.currency_combo.set('USD')
        self.currency_combo.pack(side=tk.LEFT, padx=(2, 10))
        self.currency_combo.bind('<<ComboboxSelected>>', self._on_currency_change)
        
        tk.Label(price_sub_row, text="$价格:",
                font=('Microsoft YaHei UI', 9),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT)
        self.sales_usd_var = tk.Entry(price_sub_row,
                                      font=('Microsoft YaHei UI', 10),
                                      width=12, relief=tk.GROOVE, bd=2)
        self.sales_usd_var.insert(0, "0.00")
        self.sales_usd_var.pack(side=tk.LEFT, padx=2)
        
        tk.Label(price_sub_row, text="¥价格:",
                font=('Microsoft YaHei UI', 9),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT, padx=(10, 0))
        self.sales_cny_var = tk.Entry(price_sub_row,
                                      font=('Microsoft YaHei UI', 10),
                                      width=12, relief=tk.GROOVE, bd=2)
        self.sales_cny_var.insert(0, "0.00")
        self.sales_cny_var.pack(side=tk.LEFT, padx=2)
        
        # 分类和单位
        self.category_var = self._create_input_field(sec2, "分类", 1,
                                                     placeholder="如：地球仪/装饰球/教学仪...")
        self.unit_var = self._create_input_field(sec2, "单位", 2,
                                                  placeholder="个/件/套/箱...")

        # === 球体规格区 ===
        sec3 = self._create_section(form_frame, "球体与地图规格")
        
        # 球体尺寸（下拉+自定义）
        size_row = tk.Frame(sec3, bg=self.colors['white'])
        size_row.pack(fill=tk.X, pady=8)
        tk.Label(size_row, text="球体尺寸：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')
        
        size_sub = tk.Frame(size_row, bg=self.colors['white'])
        size_sub.pack(fill=tk.X)
        
        self.sphere_size_combo = ttk.Combobox(
            size_sub, values=self.SPHERE_SIZES + ['自定义...'],
            font=('Microsoft YaHei UI', 10), state='readonly')
        self.sphere_size_combo.set('')
        self.sphere_size_combo.pack(side=tk.LEFT, fill=tk.X, expand=True,
                                    padx=(0, 5))
        self.sphere_size_combo.bind('<<ComboboxSelected>>',
                                   self._on_sphere_size_select)
        
        self.sphere_custom_var = tk.Entry(size_sub,
                                         font=('Microsoft YaHei UI', 10),
                                         width=10, relief=tk.GROOVE, bd=2)
        self.sphere_custom_var.pack(side=tk.LEFT)
        self.sphere_custom_var.insert(0, "")
        
        # 地图类型（下拉+自定义）
        maptype_row = tk.Frame(sec3, bg=self.colors['white'])
        maptype_row.pack(fill=tk.X, pady=8)
        tk.Label(maptype_row, text="地图类型：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')
        
        maptype_sub = tk.Frame(maptype_row, bg=self.colors['white'])
        maptype_sub.pack(fill=tk.X)
        
        self.map_type_combo = ttk.Combobox(
            maptype_sub, values=self.MAP_TYPES + ['自定义...'],
            font=('Microsoft YaHei UI', 10), state='readonly')
        self.map_type_combo.set('')
        self.map_type_combo.pack(side=tk.LEFT, fill=tk.X, expand=True,
                                 padx=(0, 5))
        self.map_type_combo.bind('<<ComboboxSelected>>',
                                self._on_map_type_select)
        
        self.map_type_custom = tk.Entry(maptype_sub,
                                       font=('Microsoft YaHei UI', 10),
                                       width=10, relief=tk.GROOVE, bd=2)
        self.map_type_custom.pack(side=tk.LEFT)
        
        # 地图语言
        self.map_language_var = self._create_input_field(
            sec3, "地图语言", placeholder="如：中文/英文/双语...")
        
        # 地图审图号
        self.map_approval_no_var = self._create_input_field(
            sec3, "地图审图号")

        # === 外观配置区 ===
        sec4 = self._create_section(form_frame, "外观配置")
        
        # 表面类型
        self.surface_type_combo = self._create_combobox_field(
            sec4, "表面类型：", self.SURFACE_TYPES, 0)
        
        # 灯光
        self.light_type_combo = self._create_combobox_field(
            sec4, "灯光：", self.LIGHT_TYPES, 1)
        
        # 组装形式
        asm_row = tk.Frame(sec4, bg=self.colors['white'])
        asm_row.pack(fill=tk.X, pady=8)
        tk.Label(asm_row, text="组装形式：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')
        
        asm_sub = tk.Frame(asm_row, bg=self.colors['white'])
        asm_sub.pack(fill=tk.X)
        
        self.assembly_form_combo = ttk.Combobox(
            asm_sub, values=self.ASSEMBLY_FORMS,
            font=('Microsoft YaHei UI', 10), state='readonly', width=12)
        self.assembly_form_combo.set(self.ASSEMBLY_FORMS[0])
        self.assembly_form_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.assembly_form_combo.bind('<<ComboboxSelected>>',
                                     self._on_assembly_select)
        
        tk.Label(asm_sub, text="拆装备注:",
                font=('Microsoft YaHei UI', 9),
                fg='#666', bg=self.colors['white']).pack(side=tk.LEFT)
        self.assembly_remark_var = tk.Entry(asm_sub,
                                           font=('Microsoft YaHei UI', 10),
                                           relief=tk.GROOVE, bd=2)
        self.assembly_remark_var.pack(side=tk.LEFT, fill=tk.X, expand=True,
                                      padx=(5, 0))
        self.assembly_remark_var.config(state='disabled')
        
        # PP袋
        self.pp_bag_combo = self._create_combobox_field(
            sec4, "套PP袋：", self.YES_NO_OPTIONS, 3)

        # === 包装信息区 ===
        sec5 = self._create_section(form_frame, "包装信息")
        
        # 彩盒（有/无选择 + 可上传预览）
        colorbox_row = tk.Frame(sec5, bg=self.colors['white'])
        colorbox_row.pack(fill=tk.X, pady=8)
        tk.Label(colorbox_row, text="彩盒：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')
        
        cb_top = tk.Frame(sec5, bg=self.colors['white'])
        cb_top.pack(fill=tk.X)
        
        # 彩盒有无选择
        self.has_color_box_var = tk.StringVar(value='无')
        cb_radio_frame = tk.Frame(cb_top, bg=self.colors['white'])
        cb_radio_frame.pack(side=tk.LEFT, padx=(0, 15))
        for opt in ['有', '无']:
            rb = tk.Radiobutton(cb_radio_frame, text=opt,
                               variable=self.has_color_box_var, value=opt,
                               font=('Microsoft YaHei UI', 10),
                               bg=self.colors['white'],
                               command=self._on_colorbox_toggle)
            rb.pack(side=tk.LEFT, padx=5)
        
        # 缩略图预览
        self.color_box_thumb = tk.Label(cb_top, text="[未上传]",
                                        font=('Microsoft YaHei UI', 9),
                                        fg='#999', bg='#F8F8F8',
                                        relief=tk.SUNKEN,
                                        width=12, height=5)
        self.color_box_thumb.pack(side=tk.LEFT, padx=(0, 5))
        
        # 上传/预览按钮
        cb_op_frame = tk.Frame(cb_top, bg=self.colors['white'])
        cb_op_frame.pack(side=tk.LEFT)
        
        self.color_box_path = tk.StringVar()
        self.color_box_label = tk.Label(cb_op_frame, text="未选择文件",
                                        font=('Microsoft YaHei UI', 9),
                                        fg='#666', bg=self.colors['white'])
        self.color_box_label.pack(anchor='w', pady=(0,3))
        
        btn_cbr = tk.Frame(cb_op_frame, bg=self.colors['white'])
        btn_cbr.pack(fill=tk.X)
        tk.Button(btn_cbr, text="📷 上传", font=('Microsoft YaHei UI', 9),
                 command=lambda: self._upload_image('colorbox')).pack(
                 side=tk.LEFT, padx=(0, 4))
        tk.Button(btn_cbr, text="👁️ 预览", font=('Microsoft YaHei UI', 9),
                 command=lambda: self._preview_image('colorbox')).pack(
                 side=tk.LEFT, padx=2)
        
        # 内卡
        self.inner_card_combo = self._create_combobox_field(
            sec5, "内卡：", self.INNER_CARD_OPTIONS, 1)
        
        # 外箱（可上传+数量）
        outer_row = tk.Frame(sec5, bg=self.colors['white'])
        outer_row.pack(fill=tk.X, pady=8)
        tk.Label(outer_row, text="外箱预览图：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')
        
        outer_sub = tk.Frame(sec5, bg=self.colors['white'])
        outer_sub.pack(fill=tk.X)
        
        # 缩略图
        self.outer_box_thumb = tk.Label(outer_sub, text="[未上传]",
                                        font=('Microsoft YaHei UI', 9),
                                        fg='#999', bg='#F8F8F8',
                                        relief=tk.SUNKEN,
                                        width=12, height=5)
        self.outer_box_thumb.pack(side=tk.LEFT, padx=(0, 5))
        
        # 按钮区
        ob_op_frame = tk.Frame(outer_sub, bg=self.colors['white'])
        ob_op_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.outer_box_path = tk.StringVar()
        self.outer_box_label = tk.Label(ob_op_frame, text="未选择文件",
                                        font=('Microsoft YaHei UI', 9),
                                        fg='#666', bg=self.colors['white'])
        self.outer_box_label.pack(anchor='w', pady=(0,3))
        
        btn_obr = tk.Frame(ob_op_frame, bg=self.colors['white'])
        btn_obr.pack(fill=tk.X)
        
        tk.Button(btn_obr, text="📷 上传", font=('Microsoft YaHei UI', 9),
                 command=lambda: self._upload_image('outerbox')).pack(
                 side=tk.LEFT, padx=(0, 4))
        tk.Button(btn_obr, text="👁️ 预览", font=('Microsoft YaHei UI', 9),
                 command=lambda: self._preview_image('outerbox')).pack(
                 side=tk.LEFT, padx=2)
        
        # 外箱装几套
        tk.Label(ob_op_frame, text="装几套:",
                font=('Microsoft YaHei UI', 9),
                fg=self.colors['dark'], bg=self.colors['white']).pack(
                side=tk.LEFT, padx=(15, 3))
        self.outer_box_qty_var = tk.Entry(ob_op_frame,
                                         font=('Microsoft YaHei UI', 10),
                                         width=6, relief=tk.GROOVE, bd=2)
        self.outer_box_qty_var.insert(0, "1")
        self.outer_box_qty_var.pack(side=tk.LEFT)

        # 备注
        note_sec = tk.Frame(form_frame, bg=self.colors['white'])
        note_sec.pack(fill=tk.X, pady=10)
        tk.Label(note_sec, text="备注说明：",
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')
        self.note_text = tk.Text(note_sec, height=4,
                                font=('Microsoft YaHei UI', 10),
                                wrap=tk.WORD, relief=tk.GROOVE, bd=2)
        self.note_text.pack(fill=tk.X, pady=5)

        # 操作按钮
        action_frame = tk.Frame(right_frame, bg=self.colors['white'])
        action_frame.pack(fill=tk.X, padx=15, pady=20)

        save_btn = tk.Button(action_frame, text="💾 保存产品",
                            font=('Microsoft YaHei UI', 11, 'bold'),
                            bg=self.colors['primary'], fg='white',
                            activebackground=self.colors['primary_dark'],
                            width=18, height=2, cursor='hand2',
                            command=self.save_product)
        save_btn.pack(fill=tk.X)

        reset_btn = tk.Button(action_frame, text="🔄 重置表单",
                             font=('Microsoft YaHei UI', 10),
                             bg='#6C757D', fg='white',
                             activebackground='#5A6268',
                             width=18, cursor='hand2',
                             command=self.reset_form)
        reset_btn.pack(fill=tk.X, pady=(10, 0))

        # 加载初始数据
        self.refresh_data()

    # ==================== UI辅助方法 ====================

    def _create_section(self, parent, title):
        """创建分区标题和容器"""
        sec = tk.Frame(parent, bg=self.colors['white'])
        sec.pack(fill=tk.X, pady=(15, 5))

        # 分区标题
        hdr = tk.Frame(sec, bg=self.colors['primary_dark'])
        hdr.pack(fill=tk.X)
        tk.Label(hdr, text=title,
                font=('Microsoft YaHei UI', 11, 'bold'),
                fg='white', bg=self.colors['primary_dark']).pack(
                padx=10, pady=6)
        return sec

    def _create_input_field(self, parent, label_text, row=None,
                            is_number=False, placeholder='', default_val=''):
        """创建输入字段"""
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, pady=8)

        tk.Label(frame, text=label_text,
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')

        entry = tk.Entry(frame, font=('Microsoft YaHei UI', 11),
                        relief=tk.GROOVE, bd=2)
        entry.pack(fill=tk.X, ipady=6, pady=4)
        if default_val:
            entry.insert(0, default_val)
        return entry

    def _create_combobox_field(self, parent, label_text, options, row=None):
        """创建下拉框字段"""
        frame = tk.Frame(parent, bg=self.colors['white'])
        frame.pack(fill=tk.X, pady=8)

        tk.Label(frame, text=label_text,
                font=('Microsoft YaHei UI', 10, 'bold'),
                fg=self.colors['dark'], bg=self.colors['white']).pack(anchor='w')

        combo = ttk.Combobox(frame, values=options, state='readonly',
                            font=('Microsoft YaHei UI', 11))
        combo.set(options[0])
        combo.pack(fill=tk.X, ipady=5)
        return combo

    # ==================== 事件处理 ====================

    def _on_currency_change(self, event=None):
        pass  # 币种切换时可以做一些联动逻辑

    def _on_sphere_size_select(self, event=None):
        val = self.sphere_size_combo.get()
        if val == '自定义...':
            self.sphere_custom_var.focus()
        else:
            self.sphere_custom_var.delete(0, tk.END)
            self.sphere_custom_var.insert(0, val)

    def _on_map_type_select(self, event=None):
        val = self.map_type_combo.get()
        if val == '自定义...':
            self.map_type_custom.focus()
        else:
            self.map_type_custom.delete(0, tk.END)
            self.map_type_custom.insert(0, val)

    def _on_assembly_select(self, event=None):
        val = self.assembly_form_combo.get()
        if val == '拆装':
            self.assembly_remark_var.config(state=tk.NORMAL)
        else:
            self.assembly_remark_var.delete(0, tk.END)
            self.assembly_remark_var.config(state='disabled')

    def _on_colorbox_toggle(self):
        """彩盒有无切换"""
        val = self.has_color_box_var.get()
        if val == '有':
            # 显示缩略图和上传按钮区域
            try:
                self.color_box_thumb.pack(side=tk.LEFT, padx=(0, 5))
                # 按钮区父容器也显示
                for widget in self.color_box_thumb.master.winfo_children():
                    if isinstance(widget, tk.Frame) or isinstance(widget, tk.Label):
                        pass  # 保持原样
            except Exception:
                pass
        else:
            # 清除路径
            self.color_box_path.set('')
            self.color_box_label.config(text="未选择文件")
            # 清除缩略图
            self._set_thumb(self.color_box_thumb, None)

    def _upload_image(self, img_type):
        """上传图片文件，并显示缩略图预览"""
        file_types = [
            ("图片文件", "*.jpg *.jpeg *.png *.gif *.bmp"),
            ("所有文件", "*.*")
        ]
        file_path = filedialog.askopenfilename(
            title=f"选择{'产品' if img_type=='product' else '彩盒' if img_type=='colorbox' else '外箱'}图片",
            filetypes=file_types)
        
        if not file_path:
            return
        
        try:
            # 复制到项目目录
            ext = os.path.splitext(file_path)[1]
            filename = f"{img_type}_{len(os.listdir(self.image_dir))}{ext}"
            dest = os.path.join(self.image_dir, filename)
            shutil.copy2(file_path, dest)
            
            # 生成缩略图预览
            thumb = self._load_thumbnail(dest)
            
            if img_type == 'product':
                self.product_img_path.set(dest)
                self.product_img_label.config(text=os.path.basename(dest)[:15]+'..',
                                            fg=self.colors['success'])
                self._set_thumb(self.product_img_thumb, thumb)
                self.has_color_box_var.set('有')  # 上传彩盒时自动选"有"
            elif img_type == 'colorbox':
                self.color_box_path.set(dest)
                self.color_box_label.config(text=os.path.basename(dest)[:12]+'..',
                                           fg=self.colors['success'])
                self._set_thumb(self.color_box_thumb, thumb)
                self.has_color_box_var.set('有')  # 上传时自动切换为"有"
            elif img_type == 'outerbox':
                self.outer_box_path.set(dest)
                self.outer_box_label.config(text=os.path.basename(dest)[:12]+'..',
                                           fg=self.colors['success'])
                self._set_thumb(self.outer_box_thumb, thumb)
        except Exception as e:
            messagebox.showerror("错误", f"上传图片失败: {str(e)}")

    def _preview_image(self, img_type):
        """预览图片"""
        path = ''
        if img_type == 'product':
            path = self.product_img_path.get()
        elif img_type == 'colorbox':
            path = self.color_box_path.get()
        elif img_type == 'outerbox':
            path = self.outer_box_path.get()
        
        if not path or not os.path.exists(path):
            messagebox.showinfo("提示", "请先上传图片！")
            return
        
        try:
            from PIL import Image, ImageTk
            preview_win = tk.Toplevel(self.frame)
            preview_win.title("图片预览")
            
            img = Image.open(path)
            # 缩放到合适大小
            max_size = (600, 600)
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            photo = ImageTk.PhotoImage(img)
            
            lbl = tk.Label(preview_win, image=photo)
            lbl.photo = photo  # 保持引用防止被GC
            lbl.pack(padx=20, pady=20)
            
            preview_win.resizable(True, True)
        except ImportError:
            messagebox.showinfo("提示", f"图片路径:\n{path}\n\n(安装Pillow库以支持预览)")
        except Exception as e:
            messagebox.showerror("错误", f"预览失败: {str(e)}")

    def _load_thumbnail(self, img_path, size=(120, 90)):
        """加载缩略图，返回 PhotoImage 或 None"""
        try:
            from PIL import Image, ImageTk
            if not os.path.exists(img_path):
                return None
            img = Image.open(img_path)
            img.thumbnail(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except ImportError:
            # Pillow 未安装，无法生成缩略图
            return None
        except Exception as e:
            print(f"[WARN] 缩略图加载失败: {e}")
            return None

    def _set_thumb(self, thumb_label, photo):
        """设置缩略图到 Label 控件"""
        if photo is not None:
            thumb_label.config(image=photo, text='')
            thumb_label.image = photo  # 保持引用防止被GC
        else:
            try:
                thumb_label.config(image='', text='[未上传]')
            except Exception:
                pass

    # ==================== 数据操作 ====================

    def refresh_data(self):
        """刷新产品列表（完整字段 + 图片缩略图）"""
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)

        # 清空旧缩略图引用
        self._thumb_refs.clear()

        products = self.db.get_all_products()

        if not products:
            self.product_tree.insert('', 'end',
                                    values=('','暂无产品，请点击"新增产品"添加',
                                           '','','','','','','','','','','','','','','','',''))
        else:
            for product in products:
                # 获取销售价格和币种（智能回退：优先匹配币种的字段，
                # 若为0则回退到另一币种字段，避免用户填错框导致显示为0）
                currency = product.get('price_currency', 'USD')
                sp_usd = float(product.get('sales_price_usd', 0) or 0)
                sp_cny = float(product.get('sales_price_cny', 0) or 0)

                if currency == 'CNY':
                    sp_val = sp_cny if sp_cny > 0 else sp_usd
                    price_str = f"¥{sp_val:.2f}"
                else:
                    sp_val = sp_usd if sp_usd > 0 else sp_cny
                    price_str = f"${sp_val:.2f}"

                cb_str = "有" if product.get('color_box_path', '') else "无"
                ob_str = "有" if product.get('outer_box_path', '') else "无"

                values = (
                    str(product['id']),
                    product.get('product_name_cn', ''),
                    product.get('product_name_en', '') or '',
                    product.get('category', ''),
                    f"{product.get('cost_price', 0):.2f}",
                    currency,
                    price_str,
                    product.get('sphere_size', ''),
                    product.get('map_type', ''),
                    product.get('map_language', '') or '',
                    product.get('map_approval_no', '') or '',
                    product.get('surface_type', ''),
                    product.get('light_type', ''),
                    product.get('assembly_form', ''),
                    product.get('pp_bag', ''),
                    cb_str,
                    product.get('inner_card', ''),
                    ob_str,
                    str(product.get('outer_box_qty', 1)),
                )

                # 加载缩略图
                img_path = product.get('product_image_path', '')
                thumb = None
                if img_path and os.path.exists(img_path):
                    thumb = self._load_thumbnail(img_path, size=(40, 36))

                item_id = self.product_tree.insert('', 'end',
                                                   text='',
                                                   values=values,
                                                   image=thumb)
                # 保持缩略图引用防止GC回收
                if thumb:
                    self._thumb_refs[item_id] = thumb

        print(f"[OK] 已加载 {len(products)} 个产品")

    def search_products(self):
        """搜索产品（含图片缩略图）"""
        keyword = self.search_var.get().strip()

        for item in self.product_tree.get_children():
            self.product_tree.delete(item)

        # 清空旧缩略图引用
        self._thumb_refs.clear()

        products = self.db.search_products(keyword=keyword) if keyword else self.db.get_all_products()

        for product in products:
            currency = product.get('price_currency', 'USD')
            sp_usd = float(product.get('sales_price_usd', 0) or 0)
            sp_cny = float(product.get('sales_price_cny', 0) or 0)

            if currency == 'CNY':
                sp_val = sp_cny if sp_cny > 0 else sp_usd
                price_str = f"¥{sp_val:.2f}"
            else:
                sp_val = sp_usd if sp_usd > 0 else sp_cny
                price_str = f"${sp_val:.2f}"

            cb_str = "有" if product.get('color_box_path', '') else "无"
            ob_str = "有" if product.get('outer_box_path', '') else "无"

            values = (
                str(product['id']),
                product.get('product_name_cn', ''),
                product.get('product_name_en', '') or '',
                product.get('category', ''),
                f"{product.get('cost_price', 0):.2f}",
                currency,
                price_str,
                product.get('sphere_size', ''),
                product.get('map_type', ''),
                product.get('map_language', '') or '',
                product.get('map_approval_no', '') or '',
                product.get('surface_type', ''),
                product.get('light_type', ''),
                product.get('assembly_form', ''),
                product.get('pp_bag', ''),
                cb_str,
                product.get('inner_card', ''),
                ob_str,
                str(product.get('outer_box_qty', 1)),
            )

            img_path = product.get('product_image_path', '')
            thumb = None
            if img_path and os.path.exists(img_path):
                thumb = self._load_thumbnail(img_path, size=(40, 36))

            item_id = self.product_tree.insert('', 'end',
                                               text='',
                                               values=values,
                                               image=thumb)
            if thumb:
                self._thumb_refs[item_id] = thumb

    def on_product_select(self):
        """选中产品时填充表单"""
        selected = self.product_tree.selection()
        if not selected:
            return

        item = self.product_tree.item(selected[0])
        values = item['values']

        # image走tree column(#0)，values从第0列开始: [id(0), name_cn(1), ...]
        if len(values) < 1 or not str(values[0]).isdigit():
            return

        try:
            product_id = int(values[0])
            product = self.db.get_product_by_id(product_id)

            if product:
                self.selected_product_id = product_id
                self._fill_form(product)
                self.form_title_label.config(
                    text=f"✏️ 编辑: {product['product_name_cn']}")
        except Exception as e:
            print(f"选择产品时出错: {e}")
            self.selected_product_id = None

    def _fill_form(self, p):
        """用产品数据填充表单"""
        # 基本信息
        self._set_entry(self.name_cn_var, p.get('product_name_cn', ''))
        self._set_entry(self.name_en_var, p.get('product_name_en', ''))
        
        # 图片
        img_path = p.get('product_image_path', '')
        self.product_img_path.set(img_path)
        if img_path and os.path.exists(img_path):
            thumb = self._load_thumbnail(img_path)
            self._set_thumb(self.product_img_thumb, thumb)
            self.product_img_label.config(
                text=os.path.basename(img_path)[:15]+'..',
                fg=self.colors['success'])
        else:
            self._set_thumb(self.product_img_thumb, None)
            self.product_img_label.config(text="[未上传图片]", fg='#999')
        
        # 价格
        self._set_entry(self.cost_price_var, f"{p.get('cost_price', 0):.2f}")
        self.currency_combo.set(p.get('price_currency', 'USD'))
        self._set_entry(self.sales_usd_var,
                        f"{p.get('sales_price_usd', 0):.2f}")
        self._set_entry(self.sales_cny_var,
                        f"{p.get('sales_price_cny', 0):.2f}")
        
        self._set_entry(self.category_var, p.get('category', ''))
        self._set_entry(self.unit_var, p.get('unit', '个'))
        
        # 球体规格
        sphere_sz = p.get('sphere_size', '')
        if sphere_sz in self.SPHERE_SIZES:
            self.sphere_size_combo.set(sphere_sz)
            self.sphere_custom_var.delete(0, tk.END)
            self.sphere_custom_var.insert(0, sphere_sz)
        else:
            self.sphere_size_combo.set('自定义...')
            self.sphere_custom_var.delete(0, tk.END)
            self.sphere_custom_var.insert(0, sphere_sz)
        
        map_tp = p.get('map_type', '')
        if map_tp in self.MAP_TYPES:
            self.map_type_combo.set(map_tp)
            self.map_type_custom.delete(0, tk.END)
            self.map_type_custom.insert(0, map_tp)
        else:
            self.map_type_combo.set('自定义...')
            self.map_type_custom.delete(0, tk.END)
            self.map_type_custom.insert(0, map_tp)
        
        self._set_entry(self.map_language_var, p.get('map_language', ''))
        self._set_entry(self.map_approval_no_var, p.get('map_approval_no', ''))
        
        # 外观配置
        surface = p.get('surface_type', '')
        self.surface_type_combo.set(surface if surface in self.SURFACE_TYPES
                                    else self.SURFACE_TYPES[0])
        
        light = p.get('light_type', '')
        self.light_type_combo.set(light if light in self.LIGHT_TYPES
                                  else self.LIGHT_TYPES[0])
        
        assembly = p.get('assembly_form', '组装')
        self.assembly_form_combo.set(assembly if assembly in self.ASSEMBLY_FORMS
                                     else self.ASSEMBLY_FORMS[0])
        self._on_assembly_select()
        self._set_entry(self.assembly_remark_var, p.get('assembly_remark', ''))
        
        ppbag = p.get('pp_bag', '否')
        self.pp_bag_combo.set(ppbag if ppbag in self.YES_NO_OPTIONS
                               else self.YES_NO_OPTIONS[1])
        
        # 包装
        cb_path = p.get('color_box_path', '')
        self.color_box_path.set(cb_path)
        if cb_path and os.path.exists(cb_path):
            thumb = self._load_thumbnail(cb_path)
            self._set_thumb(self.color_box_thumb, thumb)
            self.color_box_label.config(text=os.path.basename(cb_path)[:12]+'..',
                                       fg=self.colors['success'])
            self.has_color_box_var.set('有')
        else:
            self._set_thumb(self.color_box_thumb, None)
            self.color_box_label.config(text="[未上传]", fg='#999')
            self.has_color_box_var.set('无')
        
        inner = p.get('inner_card', '需要')
        self.inner_card_combo.set(inner if inner in self.INNER_CARD_OPTIONS
                                  else self.INNER_CARD_OPTIONS[0])
        
        ob_path = p.get('outer_box_path', '')
        self.outer_box_path.set(ob_path)
        if ob_path and os.path.exists(ob_path):
            thumb = self._load_thumbnail(ob_path)
            self._set_thumb(self.outer_box_thumb, thumb)
            self.outer_box_label.config(text=os.path.basename(ob_path)[:12]+'..',
                                       fg=self.colors['success'])
        else:
            self._set_thumb(self.outer_box_thumb, None)
            self.outer_box_label.config(text="[未上传]", fg='#999')
        
        self._set_entry(self.outer_box_qty_var,
                        str(p.get('outer_box_qty', 1)))
        
        # 备注
        self.note_text.delete('1.0', tk.END)
        self.note_text.insert('1.0', p.get('description', ''))

    @staticmethod
    def _set_entry(entry, value):
        """安全地设置Entry值"""
        try:
            entry.delete(0, tk.END)
            entry.insert(0, str(value))
        except:
            pass

    def add_product(self):
        self.reset_form()
        self.selected_product_id = None
        self.form_title_label.config(text="➕ 新增产品")
        self.name_cn_var.focus()

    def edit_product(self):
        selected = self.product_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择要编辑的产品！")
            return
        self.on_product_select()
        self.form_title_label.config(text="✏️ 编辑产品")

    def delete_product(self):
        selected = self.product_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请先选择要删除的产品！")
            return

        item = self.product_tree.item(selected[0])
        values = item['values']
        # image走tree column(#0)，values: [id(0), name_cn(1), ...]
        name = values[1] if len(values) > 1 else ''

        if messagebox.askyesno("确认删除",
                              f"确定要删除产品 '{name}' 吗？\n\n"
                              "[!] 如果该产品存在关联订单则无法删除！"):
            try:
                product_id = int(values[0])
                success, msg = self.db.delete_product(product_id)

                if success:
                    messagebox.showinfo("成功", msg)
                    self.refresh_data()
                    self.reset_form()
                else:
                    messagebox.showerror("错误", msg)
            except ValueError:
                messagebox.showerror("错误", "无效的产品ID！")

    def save_product(self):
        """保存产品信息（收集所有字段）"""
        # 必填验证
        name_cn = self.name_cn_var.get().strip()
        if not name_cn:
            messagebox.showerror("验证失败", "请输入中文产品名称！")
            self.name_cn_var.focus()
            return

        cost_str = self.cost_price_var.get().strip()
        try:
            cost_price = float(cost_str) if cost_str else 0
            if cost_price < 0:
                raise ValueError("成本价不能为负数")
        except ValueError as e:
            messagebox.showerror("验证失败",
                                f"无效的成本价格式！\n{e}")
            self.cost_price_var.focus()
            return

        # 收集所有字段数据
        product_data = {
            'product_name_cn': name_cn,
            'product_name_en': self.name_en_var.get().strip(),
            'category': self.category_var.get().strip() or '未分类',
            'cost_price': cost_price,
            'unit': self.unit_var.get().strip() or '个',
            'description': self.note_text.get('1.0', tk.END).strip(),
            
            # 价格
            'price_currency': self.currency_combo.get(),
            'sales_price_usd': self._safe_float(self.sales_usd_var.get()),
            'sales_price_cny': self._safe_float(self.sales_cny_var.get()),
            
            # 球体规格
            'sphere_size': self.sphere_custom_var.get().strip(),
            'map_type': self.map_type_custom.get().strip(),
            'map_language': self.map_language_var.get().strip(),
            'map_approval_no': self.map_approval_no_var.get().strip(),
            
            # 外观
            'surface_type': self.surface_type_combo.get(),
            'light_type': self.light_type_combo.get(),
            'assembly_form': self.assembly_form_combo.get(),
            'assembly_remark': self.assembly_remark_var.get().strip(),
            'pp_bag': self.pp_bag_combo.get(),
            
            # 包装
            'product_image_path': self.product_img_path.get(),
            'color_box_path': self.color_box_path.get() if self.has_color_box_var.get() == '有' else '',
            'inner_card': self.inner_card_combo.get(),
            'outer_box_path': self.outer_box_path.get(),
            'outer_box_qty': int(self.outer_box_qty_var.get() or 1),
        }

        if self.selected_product_id:
            success, msg = self.db.update_product(
                self.selected_product_id, **product_data)
        else:
            success, msg = self.db.add_product(**product_data)

        if success:
            messagebox.showinfo("操作成功", msg)
            self.refresh_data()
            self.reset_form()
        else:
            messagebox.showerror("操作失败", msg)

    @staticmethod
    def _safe_float(val):
        try:
            return float(val)
        except (ValueError, TypeError):
            return 0.0

    def reset_form(self):
        """重置表单"""
        self.selected_product_id = None

        # 清空文本框
        for var in [self.name_cn_var, self.name_en_var, self.category_var,
                    self.cost_price_var, self.unit_var, self.map_language_var,
                    self.map_approval_no_var]:
            try:
                var.delete(0, tk.END)
            except:
                pass

        # 重置数值默认值
        self.cost_price_var.insert(0, "0.00")
        self._set_entry(self.sales_usd_var, "0.00")
        self._set_entry(self.sales_cny_var, "0.00")
        self._set_entry(self.outer_box_qty_var, "1")

        # 重置下拉框
        self.currency_combo.set('USD')
        self.sphere_size_combo.set('')
        self.sphere_custom_var.delete(0, tk.END)
        self.sphere_size_combo.set('')
        self.map_type_combo.set('')
        self.map_type_custom.delete(0, tk.END)
        self.surface_type_combo.set(self.SURFACE_TYPES[0])
        self.light_type_combo.set(self.LIGHT_TYPES[0])
        self.assembly_form_combo.set(self.ASSEMBLY_FORMS[0])
        self.pp_bag_combo.set(self.YES_NO_OPTIONS[1])
        self.inner_card_combo.set(self.INNER_CARD_OPTIONS[0])

        # 重置拆装备注状态
        self.assembly_remark_var.config(state='disabled')
        self.assembly_remark_var.delete(0, tk.END)

        # 重置图片
        self.product_img_path.set("")
        self._set_thumb(self.product_img_thumb, None)
        self.product_img_label.config(text="[未上传图片]", fg='#999')
        self.color_box_path.set("")
        self._set_thumb(self.color_box_thumb, None)
        self.color_box_label.config(text="[未上传]", fg='#999')
        self.has_color_box_var.set('无')
        self.outer_box_path.set("")
        self._set_thumb(self.outer_box_thumb, None)
        self.outer_box_label.config(text="[未上传]", fg='#999')

        # 重置备注
        self.note_text.delete('1.0', tk.END)

        self.form_title_label.config(text="新增产品 / 编辑产品")

        # 取消表格选择
        for sel in self.product_tree.selection():
            self.product_tree.selection_remove(sel)
