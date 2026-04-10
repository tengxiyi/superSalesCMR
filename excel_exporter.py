# -*- coding: utf-8 -*-
"""
Excel报表导出模块
功能：导出订单数据、产品数据、统计报表到Excel文件
"""

import tkinter as tk
from tkinter import messagebox, filedialog
from datetime import datetime

try:
    from openpyxl import Workbook
    from openpyxl.styles import (Font, Alignment, Border, Side,
                                 PatternFill, NamedStyle)
    from openpyxl.utils import get_column_letter
    from openpyxl.chart import BarChart, LineChart, PieChart, Reference
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


class ExcelExporter:
    """Excel报表导出器"""

    def __init__(self, db, colors):
        self.db = db
        self.colors = colors

        if not OPENPYXL_AVAILABLE:
            messagebox.showerror("依赖缺失",
                                "Excel导出需要安装 openpyxl 库！\n\n"
                                "请执行：pip install openpyxl")
            return

        # 定义样式
        self._setup_styles()

    def _setup_styles(self):
        """设置Excel样式"""
        # 边框样式
        thin_border = Border(
            left=Side(style='thin', color='CCCCCC'),
            right=Side(style='thin', color='CCCCCC'),
            top=Side(style='thin', color='CCCCCC'),
            bottom=Side(style='thin', color='CCCCCC')
        )

        # 标题字体
        self.title_font = Font(name='Microsoft YaHei UI',
                              size=18, bold=True,
                              color='FFFFFF')

        self.header_font = Font(name='Microsoft YaHei UI',
                               size=11, bold=True,
                               color='FFFFFF')

        self.data_font = Font(name='Microsoft YaHei UI', size=10)

        # 填充颜色（openpyxl需要aRGB格式：8位hex）
        self.title_fill = PatternFill(start_color=self._to_argb(self.colors['primary']),
                                      end_color=self._to_argb(self.colors['primary']),
                                      fill_type='solid')

        self.header_fill = PatternFill(start_color=self._to_argb('#2E86AB'),
                                       end_color=self._to_argb('#2E86AB'),
                                       fill_type='solid')

        self.alt_fill = PatternFill(start_color=self._to_argb('#F8F9FA'),
                                    end_color=self._to_argb('#F8F9FA'),
                                    fill_type='solid')

        self.profit_fill = PatternFill(start_color=self._to_argb('#D4EDDA'),
                                       end_color=self._to_argb('#D4EDDA'),
                                       fill_type='solid')

        self.loss_fill = PatternFill(start_color=self._to_argb('#F8D7DA'),
                                     end_color=self._to_argb('#F8D7DA'),
                                     fill_type='solid')

        # 对齐方式
        self.center_align = Alignment(horizontal='center',
                                      vertical='center',
                                      wrap_text=True)

        self.left_align = Alignment(horizontal='left',
                                    vertical='center')

        self.right_align = Alignment(horizontal='right',
                                     vertical='center')

        self.border = thin_border

    @staticmethod
    def _to_argb(hex_color):
        """将6位hex颜色转为8位aRGB格式（openpyxl要求）"""
        if not hex_color:
            return 'FF000000'
        hex_color = hex_color.lstrip('#')
        return f'FF{hex_color.upper()}'

    def export_all_data(self):
        """导出完整数据报表（包含多个工作表）"""
        if not OPENPYXL_AVAILABLE:
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx")],
            title="导出完整销售报表",
            initialfile=f"销售报表_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )

        if not file_path:
            return

        try:
            wb = Workbook()

            # 导出订单明细
            ws_orders = wb.active
            ws_orders.title = "订单明细"
            self._export_order_sheet(ws_orders)

            # 导出产品信息
            ws_products = wb.create_sheet("产品成本价")
            self._export_product_sheet(ws_products)

            # 导出汇总统计
            ws_summary = wb.create_sheet("汇总统计")
            self._export_summary_sheet(ws_summary)

            # 导出客户排行
            ws_customer = wb.create_sheet("客户排行")
            self._export_customer_ranking(ws_customer)

            # 保存文件
            wb.save(file_path)

            messagebox.showinfo("✅ 导出成功",
                               f"报表已成功导出到：\n\n{file_path}\n\n"
                               "包含以下工作表：\n"
                               "• 订单明细\n• 产品成本价\n"
                               "• 汇总统计\n• 客户排行")

        except Exception as e:
            messagebox.showerror("❌ 导出失败",
                                f"导出过程中发生错误：\n\n{str(e)}")

    def export_dashboard_report(self):
        """从数据看板导出当前图表的详细数据"""
        if not OPENPYXL_AVAILABLE:
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx")],
            title="导出数据分析报表",
            initialfile=f"数据分析_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )

        if not file_path:
            return

        try:
            wb = Workbook()

            # 销售趋势
            ws_trend = wb.active
            ws_trend.title = "每日销售趋势"
            self._export_daily_trend(ws_trend)

            # 产品排行
            ws_product = wb.create_sheet("产品销量排行")
            self._export_product_ranking(ws_product)

            # 客户分析
            ws_customer = wb.create_sheet("客户购买分析")
            self._export_customer_analysis(ws_customer)

            # 月度报表
            ws_monthly = wb.create_sheet("月度综合报表")
            self._export_monthly_report(ws_monthly)

            # 分类分布
            ws_category = wb.create_sheet("分类销售分布")
            self._export_category_distribution(ws_category)

            wb.save(file_path)

            messagebox.showinfo("✅ 导出成功",
                               f"数据分析报表已导出到：\n\n{file_path}")

        except Exception as e:
            messagebox.showerror("❌ 导出失败", f"导出失败：\n{str(e)}")

    def export_order_list(self):
        """导出当前筛选的订单列表"""
        if not OPENPYXL_AVAILABLE:
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx")],
            title="导出订单列表",
            initialfile=f"订单列表_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )

        if not file_path:
            return

        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "订单列表"
            self._export_order_sheet(ws)
            wb.save(file_path)

            messagebox.showinfo("✅ 导出成功",
                               f"订单列表已导出到：\n\n{file_path}")

        except Exception as e:
            messagebox.showerror("❌ 导出失败", f"导出失败：\n{str(e)}")

    def _export_order_sheet(self, ws):
        """导出订单工作表"""
        orders = self.db.get_all_orders()

        # 标题
        ws.merge_cells('A1:K1')
        title_cell = ws['A1']
        title_cell.value = f"📋 订单明细表 - 导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        title_cell.font = self.title_font
        title_cell.fill = self.title_fill
        title_cell.alignment = self.center_align
        ws.row_dimensions[1].height = 40

        # 表头
        headers = ['ID', '订单号', '日期', '客户名称', '产品名称',
                  '数量', '单价(¥)', '总额(¥)', '成本价(¥)',
                  '利润(¥)', '状态']

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col)
            cell.value = header
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = self.center_align
            cell.border = self.border

        ws.row_dimensions[3].height = 25

        # 数据行
        for row_idx, order in enumerate(orders, 4):
            data = [
                order['id'],
                order['order_no'],
                order['order_date'],
                order['customer_name'],
                order['product_name'],
                order['quantity'],
                round(float(order['unit_price']), 2),
                round(float(order['total_amount']), 2),
                round(float(order.get('cost_price', 0)), 2),
                round(float(order.get('profit', 0)), 2),
                order['status']
            ]

            for col_idx, value in enumerate(data, 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.value = value
                cell.font = self.data_font
                cell.border = self.border

                # 数字右对齐
                if col_idx in [1, 6, 7, 8, 9, 10]:
                    cell.alignment = self.right_align
                    if isinstance(value, (int, float)):
                        cell.number_format = '#,##0.00' if col_idx > 6 else '#,##0'
                else:
                    cell.alignment = self.left_align

                # 利润行颜色标记
                profit_val = float(order.get('profit') or 0) if col_idx == 10 else 0
                if col_idx == 10 and row_idx > 3:
                    cell.fill = self.profit_fill if profit_val >= 0 else self.loss_fill

            # 隔行变色
            if row_idx % 2 == 0:
                for col_idx in range(1, len(data) + 1):
                    if col_idx != 10 or float(
                            order.get('profit', 0)) == 0:
                        pass

        # 设置列宽
        column_widths = [6, 16, 12, 14, 16, 8, 12, 14, 12, 12, 10]
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        # 冻结首行
        ws.freeze_panes = 'A4'

    def _export_product_sheet(self, ws):
        """导出产品工作表（扩展版 - 包含所有新字段）"""
        products = self.db.get_all_products()

        # 标题
        ws.merge_cells('A1:X1')
        title_cell = ws['A1']
        title_cell.value = f"📦 产品管理表 - 共 {len(products)} 个产品"
        title_cell.font = self.title_font
        title_cell.fill = PatternFill(start_color=self._to_argb('#28A745'),
                                      end_color=self._to_argb('#28A745'),
                                      fill_type='solid')
        title_cell.alignment = self.center_align
        ws.row_dimensions[1].height = 40

        # 扩展表头
        headers = [
            'ID', '中文品名', '英文品名', '分类', '成本价(¥)', '单位',
            '币种', '销售价($)', '销售价(¥)',
            '球体尺寸', '地图类型', '地图语言', '审图号',
            '表面类型', '灯光', '组装形式', '拆装备注',
            '套PP袋', '内卡', '外箱装几套',
            '彩盒图片', '外箱图片', '产品图片',
            '备注说明', '创建时间'
        ]

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col)
            cell.value = header
            cell.font = self.header_font
            cell.fill = self.header_fill
            cell.alignment = self.center_align
            cell.border = self.border

        ws.row_dimensions[3].height = 25

        # 数据行
        for row_idx, product in enumerate(products, 4):
            data = [
                product['id'],
                product.get('product_name_cn', ''),
                product.get('product_name_en', ''),
                product.get('category', ''),
                round(product.get('cost_price', 0), 2),
                product.get('unit', ''),
                
                # 价格信息
                product.get('price_currency', 'USD'),
                round(product.get('sales_price_usd', 0), 2),
                round(product.get('sales_price_cny', 0), 2),
                
                # 球体规格
                product.get('sphere_size', ''),
                product.get('map_type', ''),
                product.get('map_language', ''),
                product.get('map_approval_no', ''),
                
                # 外观配置
                product.get('surface_type', ''),
                product.get('light_type', ''),
                product.get('assembly_form', ''),
                product.get('assembly_remark', ''),
                product.get('pp_bag', ''),
                
                # 包装信息
                product.get('inner_card', ''),
                product.get('outer_box_qty', 1),
                os.path.basename(product.get('color_box_path', '')) if product.get('color_box_path') else '',
                os.path.basename(product.get('outer_box_path', '')) if product.get('outer_box_path') else '',
                os.path.basename(product.get('product_image_path', '')) if product.get('product_image_path') else '',
                
                # 其他
                product.get('description', ''),
                str(product.get('created_at', ''))[:19]
            ]

            for col_idx, value in enumerate(data, 1):
                cell = ws.cell(row=row_idx, column=col_idx)
                cell.value = value
                cell.font = self.data_font
                cell.border = self.border
                
                # 特定列的对齐方式
                if col_idx in [2, 3, 4, 10, 11, 12, 13, 15, 16, 
                               17, 18, 20, 21, 22, 23, 24]:
                    cell.alignment = self.left_align
                elif col_idx in [5, 7, 8, 9, 19]:
                    cell.alignment = self.right_align
                    if col_idx == 5:
                        cell.number_format = '¥#,##0.00'
                    elif col_idx in [8, 9]:
                        cell.number_format = '#,##0.00'
                else:
                    cell.alignment = self.center_align

        # 设置列宽
        column_widths = [5, 18, 16, 12, 11, 6,
                         6, 10, 10, 9, 9, 10, 13,
                         8, 8, 8, 10, 6,
                         6, 6, 10,
                         15, 15, 15,
                         25, 17]
        
        for i, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        ws.freeze_panes = 'A4'

    def _export_summary_sheet(self, ws):
        """导出汇总统计工作表"""
        summary = self.db.get_sales_summary()

        # 标题
        ws.merge_cells('A1:C1')
        ws['A1'] = "📊 销售汇总统计报告"
        ws['A1'].font = self.title_font
        ws['A1'].fill = PatternFill(start_color=self._to_argb('#6F42C1'),
                                    end_color=self._to_argb('#6F42C1'),
                                    fill_type='solid')
        ws['A1'].alignment = self.center_align
        ws.row_dimensions[1].height = 45

        # 统计指标
        metrics = [
            ("📋 订单总数", int(summary.get('total_orders', 0)), "单"),
            ("💰 销售总额", round(summary.get('total_sales', 0), 2), "元"),
            ("📈 总利润额", round(summary.get('total_profit', 0), 2), "元"),
            ("📊 平均订单额", round(summary.get('avg_amount', 0), 2), "元"),
            ("📦 商品总数", int(summary.get('total_quantity', 0)), "件"),
        ]

        for row_idx, (label, value, unit) in enumerate(metrics, 3):
            label_cell = ws.cell(row=row_idx, column=1)
            label_cell.value = label
            label_cell.font = Font(bold=True, size=12)
            label_cell.alignment = self.left_align
            label_cell.border = self.border

            value_cell = ws.cell(row=row_idx, column=2)
            value_cell.value = value
            value_cell.font = Font(size=14, bold=True,
                                  color=self.colors['success'])
            value_cell.alignment = self.center_align
            value_cell.border = self.border
            if isinstance(value, float):
                value_cell.number_format = '#,##0.00'

            unit_cell = ws.cell(row=row_idx, column=3)
            unit_cell.value = unit
            unit_cell.font = self.data_font
            unit_cell.alignment = self.center_align
            unit_cell.border = self.border

        # 列宽
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 10

    def _export_customer_ranking(self, ws):
        """导出客户排行榜"""
        customers = self.db.get_customer_ranking(limit=20)

        # 标题
        ws.merge_cells('A1:D1')
        ws['A1'] = "👥 TOP 20 客户消费排行榜"
        ws['A1'].font = self.title_font
        ws['A1'].fill = PatternFill(start_color=self._to_argb('#E83E8C'),
                                    end_color=self._to_argb('#E83E8C'),
                                    fill_type='solid')
        ws['A1'].alignment = self.center_align
        ws.row_dimensions[1].height = 40

        # 表头
        headers = ['排名', '客户名称', '订单数(单)', '消费总额(¥)',
                  '平均客单价(¥)']
        for col, h in enumerate(headers, 1):
            c = ws.cell(row=3, column=col)
            c.value = h
            c.font = self.header_font
            c.fill = self.header_fill
            c.alignment = self.center_align
            c.border = self.border

        # 数据
        for idx, customer in enumerate(customers, 1):
            avg = (float(customer['total_amount']) / customer['order_count']
                   if customer['order_count'] else 0)

            data = [idx, customer['customer_name'],
                   customer['order_count'],
                   round(customer['total_amount'], 2),
                   round(avg, 2)]

            for col_idx, val in enumerate(data, 1):
                c = ws.cell(row=idx + 3, column=col_idx)
                c.value = val
                c.font = self.data_font
                c.border = self.border
                c.alignment = self.center_align if col_idx != 2 else self.left_align

                if col_idx in [3, 4, 5]:
                    c.number_format = '#,##0.00' if col_idx > 3 else '#,##0'

        widths = [8, 18, 14, 18, 16]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

        ws.freeze_panes = 'A4'

    def _export_daily_trend(self, ws):
        """导出每日销售趋势数据"""
        daily_data = self.db.get_daily_sales(days=90)

        ws.merge_cells('A1:E1')
        ws['A1'] = "📈 每日销售趋势（近90天）"
        ws['A1'].font = self.title_font
        ws['A1'].fill = PatternFill(start_color=self._to_argb('#28A745'),
                                    end_color=self._to_argb('#28A745'),
                                    fill_type='solid')
        ws['A1'].alignment = self.center_align
        ws.row_dimensions[1].height = 40

        headers = ['日期', '订单数', '销售额(¥)', '利润(¥)', '日均销售额']
        for col, h in enumerate(headers, 1):
            c = ws.cell(row=3, column=col)
            c.value = h
            c.font = self.header_font
            c.fill = self.header_fill
            c.alignment = self.center_align
            c.border = self.border

        total_sales = sum(float(d['sales']) for d in daily_data)
        days = len(daily_data) if daily_data else 1

        for idx, day in enumerate(daily_data, 4):
            data = [day['order_date'], day['order_count'],
                   round(day['sales'], 2), round(day['profit'], 2),
                   round(total_sales / days, 2)]

            for col, val in enumerate(data, 1):
                c = ws.cell(row=idx, column=col)
                c.value = val
                c.font = self.data_font
                c.border = self.border
                c.alignment = self.center_align
                if col > 1:
                    c.number_format = '#,##0.00'

        widths = [14, 10, 16, 14, 14]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    def _export_product_ranking(self, ws):
        """导出产品排行数据"""
        products = self.db.get_product_sales_ranking(limit=15)

        ws.merge_cells('A1:F1')
        ws['A1'] = "🏆 产品销量排行榜 TOP 15"
        ws['A1'].font = self.title_font
        ws['A1'].fill = PatternFill(start_color=self._to_argb('#17A2B8'),
                                    end_color=self._to_argb('#17A2B8'),
                                    fill_type='solid')
        ws['A1'].alignment = self.center_align
        ws.row_dimensions[1].height = 40

        headers = ['排名', '产品名称', '总销量', '总销售额(¥)',
                  '总利润(¥)', '平均单价(¥)']
        for col, h in enumerate(headers, 1):
            c = ws.cell(row=3, column=col)
            c.value = h
            c.font = self.header_font
            c.fill = self.header_fill
            c.alignment = self.center_align
            c.border = self.border

        for idx, p in enumerate(products, 1):
            data = [idx, p['product_name'], p['total_qty'],
                   round(p['total_sales'], 2),
                   round(p['total_profit'], 2),
                   round(p['avg_price'], 2)]

            for col, val in enumerate(data, 1):
                c = ws.cell(row=idx + 3, column=col)
                c.value = val
                c.font = self.data_font
                c.border = self.border
                c.alignment = self.center_align if col != 2 else self.left_align
                if col > 2:
                    c.number_format = '#,##0.00'

        widths = [6, 22, 10, 16, 14, 13]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    def _export_customer_analysis(self, ws):
        """导出客户分析数据"""
        customers = self.db.get_customer_ranking(limit=15)

        ws.merge_cells('A1:D1')
        ws['A1'] = "👥 客户购买行为分析"
        ws['A1'].font = self.title_font
        ws['A1'].fill = PatternFill(start_color=self._to_argb('#6F42C1'),
                                    end_color=self._to_argb('#6F42C1'),
                                    fill_type='solid')
        ws['A1'].alignment = self.center_align
        ws.row_dimensions[1].height = 40

        headers = ['排名', '客户名称', '订单数', '总消费(¥)',
                  '客单价(¥)', '复购率评估']
        for col, h in enumerate(headers, 1):
            c = ws.cell(row=3, column=col)
            c.value = h
            c.font = self.header_font
            c.fill = self.header_fill
            c.alignment = self.center_align
            c.border = self.border

        for idx, cust in enumerate(customers, 1):
            avg = float(cust['total_amount']) / cust[
                'order_count'] if cust['order_count'] else 0
            level = "⭐⭐⭐ 高价值" if cust[
                'order_count'] >= 5 else (
                "⭐⭐ 中等" if cust['order_count'] >= 2 else "⭐ 新客户")

            data = [idx, cust['customer_name'], cust['order_count'],
                   round(cust['total_amount'], 2), round(avg, 2), level]

            for col, val in enumerate(data, 1):
                c = ws.cell(row=idx + 3, column=col)
                c.value = val
                c.font = self.data_font
                c.border = self.border
                c.alignment = self.center_align if col != 2 else self.left_align
                if col in [3, 4, 5]:
                    c.number_format = '#,##0.00' if col > 3 else '#,##0'

        widths = [6, 18, 10, 16, 13, 15]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    def _export_monthly_report(self, ws):
        """导出月度报表数据"""
        monthly = self.db.get_monthly_trend(months=24)

        ws.merge_cells('A1:F1')
        ws['A1'] = "📊 月度销售综合报表（近24个月）"
        ws['A1'].font = self.title_font
        ws['A1'].fill = PatternFill(start_color=self._to_argb('#E83E8C'),
                                    end_color=self._to_argb('#E83E8C'),
                                    fill_type='solid')
        ws['A1'].alignment = self.center_align
        ws.row_dimensions[1].height = 40

        headers = ['月份', '订单数', '销售额(¥)', '利润(¥)',
                  '销量(件)', '环比增长率']
        for col, h in enumerate(headers, 1):
            c = ws.cell(row=3, column=col)
            c.value = h
            c.font = self.header_font
            c.fill = self.header_fill
            c.alignment = self.center_align
            c.border = self.border

        prev_sales = None
        for idx, m in enumerate(monthly, 4):
            sales = m['sales']
            growth = ((sales - prev_sales) / prev_sales * 100
                     if prev_sales else 0) if sales else 0
            growth_str = f"{growth:+.1f}%" if growth != 0 else "-"

            data = [m['month'], m['order_count'],
                   round(sales, 2), round(m['profit'], 2),
                   m['qty'], growth_str]

            for col, val in enumerate(data, 1):
                c = ws.cell(row=idx, column=col)
                c.value = val
                c.font = self.data_font
                c.border = self.border
                c.alignment = self.center_align
                if col in [2, 3, 4, 5]:
                    c.number_format = '#,##0.00' if col > 2 else '#,##0'

                if col == 6:
                    if growth > 0:
                        c.font = Font(color='00AA00', bold=True,
                                     size=10)
                    elif growth < 0:
                        c.font = Font(color='CC0000', bold=True,
                                     size=10)

            prev_sales = sales

        widths = [10, 10, 16, 14, 10, 12]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    def _export_category_distribution(self, ws):
        """导出分类分布数据"""
        categories = self.db.get_category_distribution()

        ws.merge_cells('A1:E1')
        ws['A1'] = "📂 产品分类销售分布"
        ws['A1'].font = self.title_font
        ws['A1'].fill = PatternFill(start_color=self._to_argb('#FD7E14'),
                                    end_color=self._to_argb('#FD7E14'),
                                    fill_type='solid')
        ws['A1'].alignment = self.center_align
        ws.row_dimensions[1].height = 40

        headers = ['分类', '订单数', '销售额(¥)', '利润(¥)',
                  '销售占比(%)']
        for col, h in enumerate(headers, 1):
            c = ws.cell(row=3, column=col)
            c.value = h
            c.font = self.header_font
            c.fill = self.header_fill
            c.alignment = self.center_align
            c.border = self.border

        total_sales = sum(c['sales'] for c in categories)

        for idx, cat in enumerate(categories, 4):
            pct = (cat['sales'] / total_sales * 100
                  if total_sales > 0 else 0)

            data = [cat['category'], cat['order_count'],
                   round(cat['sales'], 2), round(cat['profit'], 2),
                   round(pct, 1)]

            for col, val in enumerate(data, 1):
                c = ws.cell(row=idx, column=col)
                c.value = val
                c.font = self.data_font
                c.border = self.border
                c.alignment = self.center_align if col != 1 else self.left_align
                if col in [2, 3, 4]:
                    c.number_format = ('#,##0.00' if col > 2
                                      else '#,##0')

        widths = [14, 10, 16, 14, 12]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
