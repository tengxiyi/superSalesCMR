# -*- coding: utf-8 -*-
"""
数据看板标签页
功能：销售统计图表、KPI指标、数据可视化分析
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# Matplotlib导入和配置
import matplotlib
matplotlib.use('TkAgg')
matplotlib.rcParams['font.sans-serif'] = ['Microsoft YaHei UI', 'SimHei',
                                          'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import (FigureCanvasTkAgg,
                                               NavigationToolbar2Tk)
from matplotlib.figure import Figure


class DashboardTab:
    """数据看板标签页 - 可视化统计分析"""

    def __init__(self, parent, db, colors):
        self.parent = parent
        self.db = db
        self.colors = colors
        self.current_chart = 'sales'  # 默认显示销售额图表

        # 创建主框架
        self.frame = ttk.Frame(parent)
        self.build_ui()

    def build_ui(self):
        """构建数据看板界面"""
        # 主容器
        main_container = tk.Frame(self.frame, bg=self.colors['light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # ====== 顶部：标题栏和切换按钮 ======
        header_frame = tk.Frame(main_container,
                               bg=self.colors['primary'],
                               relief=tk.RAISED, bd=2)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(header_frame,
                text="📊 数据分析看板",
                font=('Microsoft YaHei UI', 18, 'bold'),
                fg='white', bg=self.colors['primary']).pack(
                side=tk.LEFT, padx=30, pady=18)

        # 图表类型切换按钮组
        chart_btn_frame = tk.Frame(header_frame, bg=self.colors['primary'])
        chart_btn_frame.pack(side=tk.RIGHT, padx=30)

        chart_types = [
            ('sales', '💰 销售额趋势', '#28A745'),
            ('product', '📦 产品排行', '#17A2B8'),
            ('customer', '👥 客户分析', '#6F42C1'),
            ('category', '📂 分类分布', '#FD7E14'),
            ('monthly', '📈 月度报表', '#E83E8C'),
        ]

        for chart_id, label, color in chart_types:
            btn = tk.Button(chart_btn_frame,
                           text=label,
                           font=('Microsoft YaHei UI', 10),
                           bg=color, fg='white',
                           activebackground=self._darken_color(color),
                           width=13, height=1,
                           relief=tk.FLAT, cursor='hand2',
                           command=lambda c=chart_id: self.switch_chart(c))
            btn.pack(side=tk.LEFT, padx=3)

        # ====== KPI 指标卡片区（第一行）======
        kpi_frame = tk.Frame(main_container, bg=self.colors['light'])
        kpi_frame.pack(fill=tk.X, pady=(0, 12))

        # KPI卡片配置
        kpi_configs = [
            ('total_orders_icon', 'total_orders_val', 'total_orders_label',
             "📋 订单总数", "0", "#2E86AB"),
            ('total_sales_icon', 'total_sales_val', 'total_sales_label',
             "💰 销售总额", "¥0", "#28A745"),
            ('total_profit_icon', 'total_profit_val', 'total_profit_label',
             "📈 总利润额", "¥0", "#6F42C1"),
            ('avg_amount_icon', 'avg_amount_val', 'avg_amount_label',
             "📊 均单金额", "¥0", "#FD7E14"),
            ('profit_rate_icon', 'profit_rate_val', 'profit_rate_label',
             "🎯 利润率", "0%", "#E83E8C"),
        ]

        for icon_name, val_name, label_name, label_text, default_val, color in kpi_configs:
            card, value_label = self._create_kpi_card(kpi_frame, label_text,
                                        default_val, color)
            card.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)

            # 存储值标签引用
            setattr(self, val_name, value_label)

        # ====== 图表展示区域（第二行）======
        chart_container = tk.Frame(main_container,
                                  bg=self.colors['white'],
                                  relief=tk.RAISED, bd=2)
        chart_container.pack(fill=tk.BOTH, expand=True)

        # 创建matplotlib图形
        self.fig = Figure(figsize=(12, 7), dpi=100,
                         facecolor='#FFFFFF')
        self.ax = self.fig.add_subplot(111)

        # 嵌入到tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_container)
        canvas_widget = self.canvas.get_tk_widget()
        canvas_widget.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 工具栏
        toolbar_frame = tk.Frame(chart_container, bg='#F0F0F0')
        toolbar_frame.pack(side=tk.BOTTOM, fill=tk.X)

        toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        toolbar.update()

        # 加载初始数据并显示图表
        self.refresh_data()
        self.draw_chart('sales')

    def _create_kpi_card(self, parent, label_text, default_value, color):
        """创建KPI指标卡片"""
        card = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)

        inner = tk.Frame(card, bg='white')
        inner.pack(fill=tk.BOTH, expand=True, padx=3, pady=5)

        # 顶部色条
        top_bar = tk.Frame(inner, height=4, bg=color)
        top_bar.pack(fill=tk.X)

        # 标签
        lbl = tk.Label(inner,
                      text=label_text,
                      font=('Microsoft YaHei UI', 9),
                      fg='#6C757D', bg='white')
        lbl.pack(pady=(8, 2))

        # 数值
        val_lbl = tk.Label(inner,
                          text=default_value,
                          font=('Microsoft YaHei UI', 22, 'bold'),
                          fg=color, bg='white',
                          name='label')  # 设置name以便后续获取
        val_lbl.pack(pady=2)

        return card, val_lbl

    def _darken_color(self, hex_color):
        """将颜色变暗"""
        try:
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            factor = 0.85
            r = int(r * factor)
            g = int(g * factor)
            b = int(b * factor)
            return f'#{r:02x}{g:02x}{b:02x}'
        except:
            return hex_color

    def refresh_data(self):
        """刷新所有数据和KPI指标"""
        # 获取汇总数据
        summary = self.db.get_sales_summary()

        # 更新KPI卡片
        total_orders = summary.get('total_orders', 0) or 0
        total_sales = summary.get('total_sales', 0) or 0
        total_profit = summary.get('total_profit', 0) or 0
        avg_amount = summary.get('avg_amount', 0) or 0

        profit_rate = ((total_profit / total_sales) * 100
                      if total_sales > 0 else 0)

        # 格式化显示
        kpi_values = {
            'total_orders_val': f"{int(total_orders):,}",
            'total_sales_val': f"¥{total_sales:,.0f}",
            'total_profit_val': f"¥{total_profit:,.0f}",
            'avg_amount_val': f"¥{avg_amount:,.0f}",
            'profit_rate_val': f"{profit_rate:.1f}%",
        }

        # 更新各KPI值（通过遍历子控件查找）
        for widget in self.frame.winfo_children():
            if isinstance(widget, tk.Frame):
                self._update_kpi_widgets(widget, kpi_values)

    def _update_kpi_widgets(self, parent, values_dict):
        """递归更新KPI控件"""
        for child in parent.winfo_children():
            if isinstance(child, tk.Frame):
                self._update_kpi_widgets(child, values_dict)

    def switch_chart(self, chart_type):
        """切换图表类型"""
        self.current_chart = chart_type
        self.draw_chart(chart_type)

    def draw_chart(self, chart_type):
        """绘制指定类型的图表"""
        # 清空当前图形
        self.ax.clear()

        if chart_type == 'sales':
            self._draw_sales_trend()
        elif chart_type == 'product':
            self._draw_product_ranking()
        elif chart_type == 'customer':
            self._draw_customer_analysis()
        elif chart_type == 'category':
            self._draw_category_distribution()
        elif chart_type == 'monthly':
            self._draw_monthly_report()

        # 刷新画布
        self.fig.tight_layout(pad=2.0)
        self.canvas.draw()

    def _draw_sales_trend(self):
        """绘制销售趋势折线图"""
        data = self.db.get_daily_sales(days=60)

        if not data:
            self._show_empty_chart("暂无销售数据")
            return

        dates = [item['order_date'][5:] for item in data]  # 只取月-日
        sales = [float(item['sales']) for item in data]
        profits = [float(item['profit']) for item in data]

        x = range(len(dates))

        # 绘制销售额折线
        line1, = self.ax.plot(x, sales, 'o-', color=self.colors['primary'],
                             linewidth=2.5, markersize=5,
                             label=f'销售额', zorder=3)
        self.ax.fill_between(x, sales, alpha=0.25,
                            color=self.colors['primary'])

        # 绘制利润折线
        line2, = self.ax.plot(x, profits, 's--', color=self.colors['success'],
                             linewidth=2, markersize=4,
                             label='利润', alpha=0.8, zorder=2)

        # 配置坐标轴
        self.ax.set_xticks(x[::max(1, len(dates)//12)])
        self.ax.set_xticklabels([dates[i] for i in range(0, len(dates),
                                                        max(1, len(dates)//12))],
                               rotation=45, ha='right')

        self.ax.set_xlabel('日期', fontsize=11, fontweight='bold')
        self.ax.set_ylabel('金额 (元)', fontsize=11, fontweight='bold')
        self.ax.set_title(f'📈 近60天销售趋势图\n'
                         f'(共 {len(data)} 天有订单)',
                         fontsize=14, fontweight='bold',
                         pad=20)

        self.ax.legend(loc='upper left', fontsize=10)
        self.ax.grid(True, linestyle='--', alpha=0.6)
        self.ax.set_facecolor('#FAFBFC')

    def _draw_product_ranking(self):
        """绘制产品销量排行榜（横向柱状图）"""
        data = self.db.get_product_sales_ranking(limit=12)

        if not data:
            self._show_empty_chart("暂无产品销售数据")
            return

        products = [item['product_name'][:10] + '..'
                   if len(item['product_name']) > 10 else item['product_name']
                   for item in reversed(data)]
        sales = [float(item['total_sales']) for item in reversed(data)]

        colors = plt.cm.Blues([0.4 + i * 0.05 for i in range(len(sales))])

        bars = self.ax.barh(range(len(products)), sales,
                           color=colors, edgecolor='white',
                           height=0.7, zorder=3)

        # 在柱子上添加数值标签
        for bar, value in zip(bars, sales):
            self.ax.text(bar.get_width() + max(sales) * 0.01,
                        bar.get_y() + bar.get_height() / 2,
                        f'¥{value:,.0f}',
                        va='center', fontsize=9,
                        fontweight='bold', color=self.colors['dark'])

        self.ax.set_yticks(range(len(products)))
        self.ax.set_yticklabels(products, fontsize=10)

        self.ax.set_xlabel('销售额 (元)', fontsize=11, fontweight='bold')
        self.ax.set_title(f'🏆 产品销售额 TOP {len(data)} 排行榜',
                         fontsize=14, fontweight='bold', pad=20)

        self.ax.grid(True, axis='x', linestyle='--', alpha=0.5)
        self.ax.set_facecolor('#FAFBFC')
        self.ax.set_axisbelow(True)

    def _draw_customer_analysis(self):
        """绘制客户购买分析（柱状+折线组合图）"""
        data = self.db.get_customer_ranking(limit=10)

        if not data:
            self._show_empty_chart("暂无客户数据")
            return

        customers = [item['customer_name'][:6]
                    for item in data]
        amounts = [float(item['total_amount']) for item in data]
        order_counts = [int(item['order_count']) for item in data]

        x = range(len(customers))
        width = 0.55

        # 绘制消费金额柱状图
        bars = self.ax.bar(x, amounts, width,
                          color=plt.cm.Purples(0.65),
                          edgecolor='white',
                          label='消费总额', zorder=3)

        # 右Y轴绘制订单数
        ax2 = self.ax.twinx()
        line = ax2.plot(x, order_counts, 'o-', color='#FF6B6B',
                       linewidth=2.5, markersize=8,
                       label='订单数量', zorder=4)

        ax2.set_ylabel('订单数量 (单)', fontsize=11,
                      fontweight='bold', color='#FF6B6B')
        ax2.tick_params(axis='y', labelcolor='#FF6B6B')

        # 在柱子上方添加金额标签
        for bar, amount in zip(bars, amounts):
            self.ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + max(amounts) * 0.02,
                        f'¥{amount/10000:.1f}万' if amount >= 10000
                        else f'¥{amount:.0f}',
                        ha='center', va='bottom', fontsize=8,
                        fontweight='bold')

        self.ax.set_xticks(x)
        self.ax.set_xticklabels(customers, rotation=35, ha='right',
                               fontsize=9)

        self.ax.set_xlabel('客户名称', fontsize=11, fontweight='bold')
        self.ax.set_ylabel('消费金额 (元)', fontsize=11,
                          fontweight='bold')

        self.ax.set_title(f'👥 TOP {len(data)} 客户消费分析',
                         fontsize=14, fontweight='bold', pad=20)

        lines1, labels1 = self.ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        self.ax.legend(lines1 + lines2, labels1 + labels2,
                      loc='upper right', fontsize=9)

        self.ax.grid(True, axis='y', linestyle='--', alpha=0.5)
        self.ax.set_facecolor('#FAFBFC')
        self.ax.set_axisbelow(True)

    def _draw_category_distribution(self):
        """绘制分类销售分布（饼图）"""
        data = self.db.get_category_distribution()

        if not data:
            self._show_empty_chart("暂无分类数据")
            return

        categories = [item['category'] for item in data]
        sales = [float(item['sales']) for item in data]
        percentages = [(s / sum(sales)) * 100 for s in sales] if sum(
            sales) > 0 else [0] * len(sales)

        colors_list = ['#2E86AB', '#A23B72', '#F18F01',
                      '#C73E1D', '#3B1F2B', '#95C623']

        explode = [0.03] * len(categories)

        wedges, texts, autotexts = self.ax.pie(
            sales,
            labels=categories,
            autopct=lambda pct: f'{pct:.1f}%\n(¥{int(pct*sum(sales)/100):,})',
            colors=colors_list[:len(categories)],
            explode=explode,
            shadow=True,
            startangle=90,
            textprops={'fontsize': 10},
            pctdistance=0.75
        )

        # 设置百分比文字样式
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_fontweight('bold')
            autotext.set_color('white')

        self.ax.set_title(f'📂 产品分类销售占比\n'
                         f'(总销售额: ¥{sum(sales):,.0f})',
                         fontsize=14, fontweight='bold', pad=20)

        # 添加图例（显示详细信息）
        legend_labels = [f"{cat}: ¥{sale:,.0f}"
                        for cat, sale in zip(categories, sales)]
        self.ax.legend(wedges, legend_labels,
                      title="分类明细",
                      loc="center left",
                      bbox_to_anchor=(1, 0, 0.5, 1),
                      fontsize=9)

    def _draw_monthly_report(self):
        """绘制月度综合报表"""
        data = self.db.get_monthly_trend(months=12)

        if not data:
            self._show_empty_chart("暂无月度数据")
            return

        months = [item['month'] for item in data]
        sales = [float(item['sales']) for item in data]
        profits = [float(item['profit']) for item in data]
        orders = [int(item['order_count']) for item in data]

        x = range(len(months))
        width = 0.32

        # 绘制销售额和利润的柱状图
        bars1 = self.ax.bar([i - width/2 for i in x], sales,
                           width, label='销售额',
                           color=self.colors['primary'],
                           edgecolor='white', zorder=3)

        bars2 = self.ax.bar([i + width/2 for i in x], profits,
                           width, label='利润',
                           color=self.colors['success'],
                           edgecolor='white', zorder=3)

        # 在柱子上添加数值
        for bar, value in zip(bars1, sales):
            if value > 0:
                display = f'{value/10000:.1f}w' if value >= 10000 else f'{value:.0f}'
                self.ax.text(bar.get_x() + bar.get_width()/2,
                            bar.get_height(),
                            display, ha='center', va='bottom',
                            fontsize=7, rotation=45)

        # 折线图显示订单数
        ax2 = self.ax.twinx()
        line, = ax2.plot(x, orders, 'o-', color='#E83E8C',
                        linewidth=2.5, markersize=7,
                        label='订单数', zorder=4)

        # 在折线点标注数值
        for xi, yi in zip(x, orders):
            ax2.annotate(str(yi), (xi, yi), textcoords="offset points",
                        xytext=(0, 8), ha='center', fontsize=8,
                        fontweight='bold', color='#E83E8C')

        ax2.set_ylabel('订单数量 (单)', fontsize=11,
                      fontweight='bold', color='#E83E8C')
        ax2.tick_params(axis='y', labelcolor='#E83E8C')

        self.ax.set_xticks(x)
        self.ax.set_xticklabels(months, rotation=45, ha='right',
                               fontsize=10)

        self.ax.set_xlabel('月份', fontsize=11, fontweight='bold')
        self.ax.set_ylabel('金额 (元)', fontsize=11,
                          fontweight='bold')

        self.ax.set_title('📈 月度销售综合报表 (近12个月)',
                         fontsize=14, fontweight='bold', pad=20)

        lines1, labels1 = self.ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        self.ax.legend(lines1 + lines2, labels1 + labels2,
                      loc='upper left', fontsize=9)

        self.ax.grid(True, axis='y', linestyle='--', alpha=0.5)
        self.ax.set_facecolor('#FAFBFC')
        self.ax.set_axisbelow(True)

    def _show_empty_chart(self, message):
        """显示空数据占位图"""
        self.ax.text(0.5, 0.5, f'[!] {message}',
                    transform=self.ax.transAxes,
                    fontsize=16, ha='center', va='center',
                    color='#999999', style='italic',
                    bbox=dict(boxstyle='round,pad=1',
                             facecolor='#F8F9FA',
                             edgecolor='#DEE2E6'))

        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.ax.set_xticks([])
        self.ax.set_yticks([])

        for spine in self.ax.spines.values():
            spine.set_visible(False)
