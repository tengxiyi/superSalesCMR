# -*- coding: utf-8 -*-
"""
超级销售客户管理系统 (Super Sales CRM)
主程序入口 - Windows风格界面
包含：产品管理、订单录入、订单列表、数据看板
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import os

# 导入自定义模块
from database import DatabaseManager
from product_tab import ProductTab
from order_tab import OrderTab
from order_list_tab import OrderListTab
from dashboard_tab import DashboardTab


class SuperSalesCRM:
    """销售管理系统主窗口"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("超级销售客户管理系统 v1.0")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 700)

        # 设置Windows风格图标（如果可用）
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass

        # 初始化数据库
        self.db = DatabaseManager()

        # 配置样式
        self.setup_styles()

        # 构建UI界面
        self.build_ui()

        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_styles(self):
        """配置ttk样式 - Windows现代风格"""
        style = ttk.Style()

        # 尝试使用clam或vista主题
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        elif 'vista' in available_themes:
            style.theme_use('vista')

        # 自定义颜色方案
        self.colors = {
            'primary': '#2E86AB',      # 主色调-蓝色
            'primary_dark': '#1B5E7E',  # 深蓝色
            'secondary': '#A23B72',     # 次要色-紫红
            'success': '#28A745',       # 成功色-绿色
            'warning': '#FFC107',       # 警告色-黄色
            'danger': '#DC3545',        # 危险色-红色
            'light': '#F8F9FA',         # 浅色背景
            'dark': '#343A40',          # 深色文字
            'white': '#FFFFFF',
            'border': '#DEE2E6',
        }

        # 配置各种控件样式
        style.configure('Title.TLabel',
                       font=('Microsoft YaHei UI', 12, 'bold'),
                       foreground=self.colors['primary'])

        style.configure('Info.TLabel',
                       font=('Microsoft YaHei UI', 10),
                       foreground=self.colors['dark'])

        style.configure('Header.TFrame', background=self.colors['primary'])
        style.configure('Content.TFrame', background=self.colors['light'])
        style.configure('Card.TFrame', background=self.colors['white'])

        style.configure('Primary.TButton',
                       font=('Microsoft YaHei UI', 10),
                       padding=10)
        style.configure('Success.TButton',
                       font=('Microsoft YaHei UI', 10))
        style.configure('Export.TButton',
                       font=('Microsoft YaHei UI', 11, 'bold'))

        style.configure('Treeview',
                       font=('Microsoft YaHei UI', 9),
                       rowheight=30)
        style.configure('Treeview.Heading',
                       font=('Microsoft YaHei UI', 10, 'bold'))

        style.map('Treeview',
                 background=[('selected', self.colors['primary'])],
                 foreground=[('selected', self.colors['white'])])

    def build_ui(self):
        """构建完整UI界面"""
        # ====== 顶部信息栏 ======
        self.header_frame = tk.Frame(self.root,
                                     bg=self.colors['primary'],
                                     height=80)
        self.header_frame.pack(fill=tk.X, side=tk.TOP)
        self.header_frame.pack_propagate(False)

        # 左侧标题区
        title_frame = tk.Frame(self.header_frame, bg=self.colors['primary'])
        title_frame.pack(side=tk.LEFT, padx=20, pady=15)

        tk.Label(title_frame,
                text="📊 超级销售CRM",
                font=('Microsoft YaHei UI', 22, 'bold'),
                fg='white',
                bg=self.colors['primary']).pack(anchor='w')

        tk.Label(title_frame,
                text="Sales Customer Management System",
                font=('Microsoft YaHei UI', 10),
                fg='#B8D4E3',
                bg=self.colors['primary']).pack(anchor='w')

        # 右侧信息区
        info_frame = tk.Frame(self.header_frame, bg=self.colors['primary'])
        info_frame.pack(side=tk.RIGHT, padx=20, pady=15)

        current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M")
        self.time_label = tk.Label(info_frame,
                                  text=f"🕐 {current_time}",
                                  font=('Microsoft YaHei UI', 10),
                                  fg='white',
                                  bg=self.colors['primary'])
        self.time_label.pack(anchor='e')

        self.update_time()

        # ====== 菜单栏 ======
        self.create_menu_bar()

        # ====== 工具栏 ======
        self.create_toolbar()

        # ====== 标签页容器 ======
        self.create_notebook()

    def update_time(self):
        """更新时间显示"""
        current_time = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
        self.time_label.config(text=f"🕐 {current_time}")
        self.root.after(1000, self.update_time)

    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root, font=('Microsoft YaHei UI', 10))

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="📁 文件", menu=file_menu)
        file_menu.add_command(label="🔄 刷新数据", command=self.refresh_current_tab, accelerator="F5")
        file_menu.add_separator()
        file_menu.add_command(label="📤 导出Excel报表", command=self.export_excel_from_menu)
        file_menu.add_separator()
        file_menu.add_command(label="❌ 退出系统", command=self.on_closing, accelerator="Alt+F4")

        # 产品管理菜单
        product_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="📦 产品管理", menu=product_menu)
        product_menu.add_command(label="⚙️ 设置产品信息",
                               command=lambda: self.select_tab(1),
                               accelerator="Ctrl+P")
        product_menu.add_command(label="➕ 新增产品",
                               command=lambda: self.product_tab.add_product())
        product_menu.add_separator()
        product_menu.add_command(label="📋 产品列表",
                               command=lambda: self.select_tab(1))

        # 订单菜单
        order_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="🛒 订单管理", menu=order_menu)
        order_menu.add_command(label="📝 录入订单",
                              command=lambda: self.select_tab(0),
                              accelerator="Ctrl+N")
        order_menu.add_command(label="📋 订单列表",
                              command=lambda: self.select_tab(2))
        order_menu.add_separator()
        order_menu.add_command(label="🔍 查询订单",
                              command=lambda: self.order_list_tab.search_orders())

        # 统计报表菜单
        report_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="📈 统计报表", menu=report_menu)
        report_menu.add_command(label="📊 打开数据看板",
                               command=lambda: self.select_tab(3),
                               accelerator="Ctrl+D")
        report_menu.add_command(label="💰 销售额统计",
                               command=lambda: self.show_report('sales'))
        report_menu.add_command(label="📦 产品销量排行",
                               command=lambda: self.show_report('product'))
        report_menu.add_command(label="👥 客户购买分析",
                               command=lambda: self.show_report('customer'))
        report_menu.add_separator()
        report_menu.add_command(label="📤 导出当前报表",
                               command=self.export_excel_from_menu)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0, font=('Microsoft YaHei UI', 10))
        menubar.add_cascade(label="❓ 帮助", menu=help_menu)
        help_menu.add_command(label="ℹ️ 关于系统", command=self.show_about)
        help_menu.add_command(label="📖 使用帮助", command=self.show_help)

        self.root.config(menu=menubar)

        # 绑定快捷键
        self.root.bind('<Control-n>', lambda e: self.select_tab(0))
        self.root.bind('<Control-p>', lambda e: self.select_tab(1))
        self.root.bind('<Control-d>', lambda e: self.select_tab(3))
        self.root.bind('<F5>', lambda e: self.refresh_current_tab())

    def create_toolbar(self):
        """创建工具栏"""
        toolbar = tk.Frame(self.root, bg=self.colors['light'],
                          height=50, relief=tk.RAISED, bd=1)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        toolbar.pack_propagate(False)

        # 快捷按钮组
        btn_style = {'font': ('Microsoft YaHei UI', 9), 'width': 12, 'height': 1,
                    'relief': tk.FLAT, 'cursor': 'hand2'}

        btn_new = tk.Button(toolbar, text="📝 录入订单", **btn_style,
                           bg=self.colors['primary'], fg='white',
                           activebackground=self.colors['primary_dark'],
                           command=lambda: self.select_tab(0))
        btn_new.pack(side=tk.LEFT, padx=5, pady=8)

        btn_product = tk.Button(toolbar, text="📦 产品管理", **btn_style,
                               bg=self.colors['success'], fg='white',
                               activebackground='#218838',
                               command=lambda: self.select_tab(1))
        btn_product.pack(side=tk.LEFT, padx=5, pady=8)

        btn_orders = tk.Button(toolbar, text="📋 订单列表", **btn_style,
                              bg=self.colors['warning'], fg=self.colors['dark'],
                              activebackground='#E0A800',
                              command=lambda: self.select_tab(2))
        btn_orders.pack(side=tk.LEFT, padx=5, pady=8)

        btn_dashboard = tk.Button(toolbar, text="📊 数据看板", **btn_style,
                                 bg=self.colors['secondary'], fg='white',
                                 activebackground='#7D2956',
                                 command=lambda: self.select_tab(3))
        btn_dashboard.pack(side=tk.LEFT, padx=5, pady=8)

        # 分隔符
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT,
                                                        fill=tk.Y, padx=10, pady=5)

        # 导出按钮
        btn_export = tk.Button(toolbar, text="📥 导出Excel", **btn_style,
                              bg='#17A2B8', fg='white',
                              activebackground='#138496',
                              command=self.export_excel_from_menu)
        btn_export.pack(side=tk.LEFT, padx=5, pady=8)

        # 刷新按钮
        btn_refresh = tk.Button(toolbar, text="🔄 刷新数据", **btn_style,
                               bg='#6C757D', fg='white',
                               activebackground='#5A6268',
                               command=self.refresh_current_tab)
        btn_refresh.pack(side=tk.RIGHT, padx=5, pady=8)

    def create_notebook(self):
        """创建标签页容器 - 使用Frame容器替代Notebook，避免重复标签"""
        # 主内容区域
        content_frame = tk.Frame(self.root, bg=self.colors['light'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # 使用Stackable Frames方式管理页面切换（通过工具栏按钮控制）
        self.tab_frames = {}

        # 创建4个标签页Frame
        self.order_tab = OrderTab(content_frame, self.db, self.colors)
        self.product_tab = ProductTab(content_frame, self.db, self.colors)
        self.order_list_tab = OrderListTab(content_frame, self.db, self.colors)
        self.dashboard_tab = DashboardTab(content_frame, self.db, self.colors)

        # 将所有frame存入字典
        self.tab_frames[0] = self.order_tab.frame
        self.tab_frames[1] = self.product_tab.frame
        self.tab_frames[2] = self.order_list_tab.frame
        self.tab_frames[3] = self.dashboard_tab.frame

        # 初始显示第一个页面（录入订单）
        self._current_tab = 0
        self._show_tab(0)

    def _show_tab(self, tab_index):
        """显示指定标签页（隐藏其他页）"""
        for idx, frame in self.tab_frames.items():
            if idx == tab_index:
                frame.pack(fill=tk.BOTH, expand=True)
            else:
                frame.forget()
        self._current_tab = tab_index

    def select_tab(self, tab_index):
        """外部调用接口：切换到指定标签页"""
        self._show_tab(tab_index)

    def refresh_current_tab(self):
        """刷新当前标签页数据"""
        tabs = [self.order_tab, self.product_tab,
                self.order_list_tab, self.dashboard_tab]
        tabs[self._current_tab].refresh_data()
        messagebox.showinfo("刷新完成", "数据已成功刷新！")

    def export_excel_from_menu(self):
        """从菜单导出Excel"""
        from excel_exporter import ExcelExporter
        exporter = ExcelExporter(self.db, self.colors)

        if self._current_tab == 3:  # 数据看板页面
            exporter.export_dashboard_report()
        elif self._current_tab == 2:  # 订单列表
            exporter.export_order_list()
        else:
            exporter.export_all_data()

    def show_report(self, report_type):
        """显示指定类型的报表"""
        self.select_tab(3)  # 切换到数据看板
        self.dashboard_tab.switch_chart(report_type)

    def show_about(self):
        """显示关于对话框"""
        about_text = """
╔═══════════════════════════════════════╗
║       超级销售客户管理系统              ║
║         Super Sales CRM               ║
╠═══════════════════════════════════════╣
║  版本：v1.0                          ║
║  功能：                              ║
║  • 产品信息管理                      ║
║  • 订单录入与管理                     ║
║  • 销售数据统计分析                   ║
║  • Excel报表导出                      ║
╠═══════════════════════════════════════╣
║  © 2026 Super Sales CRM Team         ║
╚═══════════════════════════════════════╝
        """
        messagebox.showinfo("关于系统", about_text)

    def show_help(self):
        """显示帮助信息"""
        help_text = """
【快捷键说明】
• Ctrl+N : 快速录入订单
• Ctrl+P : 打开产品管理
• Ctrl+D : 打开数据看板
• F5     : 刷新当前页面数据

【操作流程】
1. 首先在"产品管理"中添加产品和设置成本价
2. 在"录入订单"标签页填写订单信息并保存
3. 在"订单列表"查看和管理所有订单
4. 在"数据看板"查看可视化图表和分析
5. 点击"导出Excel"导出数据报表

【注意事项】
• 产品名称请保持一致性以便统计
• 建议定期备份数据库文件 sales_crm.db
        """
        messagebox.showinfo("使用帮助", help_text)

    def on_closing(self):
        """关闭程序前的处理"""
        if messagebox.askokcancel("退出确认",
                                  "确定要退出销售管理系统吗？\n\n"
                                  "建议先导出重要数据进行备份。"):
            self.db.close()
            self.root.destroy()

    def run(self):
        """运行主程序"""
        self.root.mainloop()


if __name__ == "__main__":
    app = SuperSalesCRM()
    app.run()
