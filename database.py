# -*- coding: utf-8 -*-
"""
数据库管理模块
负责SQLite数据库的初始化、连接和基础操作
"""

import sqlite3
import os
from datetime import datetime


class DatabaseManager:
    """数据库管理器 - 管理所有数据存储操作"""

    def __init__(self, db_path='sales_crm.db'):
        self.db_path = db_path
        self.conn = None
        self.connect()
        self.init_tables()

    def connect(self):
        """建立数据库连接"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row  # 返回字典形式的结果
            print(f"[OK] 数据库连接成功: {self.db_path}")
        except sqlite3.Error as e:
            print(f"[ERROR] 数据库连接失败: {e}")
            raise

    def init_tables(self):
        """初始化数据库表结构"""
        cursor = self.conn.cursor()

        # ====== 产品表（扩展版 - 支持地球仪/球体产品） ======
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name_cn TEXT NOT NULL,           -- 中文产品名称
                product_name_en TEXT DEFAULT '',          -- 英文产品名称
                category TEXT DEFAULT '未分类',
                cost_price REAL NOT NULL DEFAULT 0,      -- 成本价
                price_currency TEXT DEFAULT 'USD',        -- 销售价格币种 (USD/CNY)
                sales_price_usd REAL DEFAULT 0,          -- 美金销售价格
                sales_price_cny REAL DEFAULT 0,          -- 人民币销售价格
                unit TEXT DEFAULT '个',
                
                -- 球体规格
                sphere_size TEXT DEFAULT '',              -- 球体尺寸 (8cm/10cm/10.6cm等)
                map_type TEXT DEFAULT '',                 -- 地图类型 (政区/地形/政区地形/线框)
                map_language TEXT DEFAULT '',             -- 地图语言
                map_approval_no TEXT DEFAULT '',          -- 地图审图号
                
                -- 外观配置
                surface_type TEXT DEFAULT '',             -- 表面类型: 哑面/光面
                light_type TEXT DEFAULT '',               -- 灯光: 充电灯/插电灯/无灯
                assembly_form TEXT DEFAULT '',            -- 组装形式: 组装/拆装
                assembly_remark TEXT DEFAULT '',           -- 拆装备注
                pp_bag TEXT DEFAULT '否',                 -- 是否套PP袋: 是/否
                
                -- 包装信息
                color_box_path TEXT DEFAULT '',            -- 彩盒图片路径
                inner_card TEXT DEFAULT '需要',            -- 内卡: 需要/不需要
                outer_box_path TEXT DEFAULT '',            -- 外箱图片路径
                outer_box_qty INTEGER DEFAULT 1,           -- 外箱装几套
                product_image_path TEXT DEFAULT '',        -- 产品图片路径
                
                description TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 检查是否需要迁移旧表结构（兼容已有数据库）
        self._migrate_products_table(cursor)

        # ====== 订单表 ======
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_no TEXT NOT NULL UNIQUE,
                customer_name TEXT NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                unit_price REAL NOT NULL DEFAULT 0,
                cost_price REAL DEFAULT 0,
                total_amount REAL GENERATED ALWAYS AS (quantity * unit_price) STORED,
                profit REAL GENERATED ALWAYS AS (quantity * (unit_price - cost_price)) STORED,
                profit_rate REAL GENERATED ALWAYS AS (
                    CASE WHEN quantity * unit_price > 0 
                         THEN (quantity * (unit_price - cost_price)) / (quantity * unit_price) * 100 
                         ELSE 0 
                    END
                ) STORED,
                order_date DATE NOT NULL,
                status TEXT DEFAULT '已完成',
                payment_method TEXT DEFAULT '现金',
                remark TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_name) REFERENCES products(product_name)
            )
        ''')

        # ====== 客户表（可选，用于更详细的客户信息）=====
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL UNIQUE,
                phone TEXT DEFAULT '',
                address TEXT DEFAULT '',
                company TEXT DEFAULT '',
                total_orders INTEGER DEFAULT 0,
                total_amount REAL DEFAULT 0,
                first_order_date DATE,
                last_order_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        self.conn.commit()
        print("[OK] 数据库表初始化完成")

    def _migrate_products_table(self, cursor):
        """迁移旧版products表到新结构"""
        # 检查是否有新字段
        cursor.execute("PRAGMA table_info(products)")
        columns = [col[1] for col in cursor.fetchall()]

        # 如果没有新字段，说明是旧表，需要迁移
        if 'product_name_cn' not in columns and 'product_name' in columns:
            print("[INFO] 检测到旧版产品表，正在迁移...")
            
            # 重命名旧表
            cursor.execute('ALTER TABLE products RENAME TO products_old')
            
            # 创建新表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_name_cn TEXT NOT NULL,
                    product_name_en TEXT DEFAULT '',
                    category TEXT DEFAULT '未分类',
                    cost_price REAL NOT NULL DEFAULT 0,
                    price_currency TEXT DEFAULT 'USD',
                    sales_price_usd REAL DEFAULT 0,
                    sales_price_cny REAL DEFAULT 0,
                    unit TEXT DEFAULT '个',
                    
                    sphere_size TEXT DEFAULT '',
                    map_type TEXT DEFAULT '',
                    map_language TEXT DEFAULT '',
                    map_approval_no TEXT DEFAULT '',
                    
                    surface_type TEXT DEFAULT '',
                    light_type TEXT DEFAULT '',
                    assembly_form TEXT DEFAULT '',
                    assembly_remark TEXT DEFAULT '',
                    pp_bag TEXT DEFAULT '否',
                    
                    color_box_path TEXT DEFAULT '',
                    inner_card TEXT DEFAULT '需要',
                    outer_box_path TEXT DEFAULT '',
                    outer_box_qty INTEGER DEFAULT 1,
                    product_image_path TEXT DEFAULT '',
                    
                    description TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 迁移数据：将旧的product_name映射到product_name_cn
            cursor.execute('''
                INSERT INTO products (
                    product_name_cn, category, cost_price, 
                    unit, description, created_at, updated_at
                )
                SELECT product_name, category, cost_price, 
                       unit, description, created_at, updated_at
                FROM products_old
            ''')
            
            # 删除旧表
            cursor.execute('DROP TABLE products_old')
            self.conn.commit()
            print("[OK] 产品表迁移完成")
        
        # 更新订单表的外键引用兼容性
        # orders表引用的是product_name，需要改为引用product_name_cn
        # 通过在查询时使用LEFT JOIN处理

    # ==================== 产品操作 ====================

    def add_product(self, **kwargs):
        """添加新产品（支持完整字段）"""
        try:
            cursor = self.conn.cursor()
            
            # 构建字段列表和值
            fields = [
                'product_name_cn', 'category', 'cost_price', 'unit', 'description',
                'product_name_en', 'price_currency', 'sales_price_usd', 'sales_price_cny',
                'sphere_size', 'map_type', 'map_language', 'map_approval_no',
                'surface_type', 'light_type', 'assembly_form', 'assembly_remark',
                'pp_bag', 'color_box_path', 'inner_card', 'outer_box_path',
                'outer_box_qty', 'product_image_path'
            ]
            
            values = [kwargs.get(field, '') for field in fields]
            placeholders = ', '.join(['?'] * len(fields))
            field_names = ', '.join(fields)
            
            cursor.execute(f'''
                INSERT INTO products ({field_names})
                VALUES ({placeholders})
            ''', values)
            self.conn.commit()
            return True, "产品添加成功！"
        except sqlite3.IntegrityError as e:
            if 'UNIQUE constraint failed' in str(e):
                return False, f"中文产品名 '{kwargs.get('product_name_cn', '')}' 已存在！"
            return False, f"添加失败(唯一约束): {str(e)}"
        except Exception as e:
            return False, f"添加失败: {str(e)}"

    def update_product(self, product_id, **kwargs):
        """更新产品信息"""
        try:
            # 过滤掉None值
            valid_kwargs = {k: v for k, v in kwargs.items() if v is not None}
            if not valid_kwargs:
                return False, "没有需要更新的字段"
                
            set_clause = ', '.join([f"{k} = ?" for k in valid_kwargs.keys()])
            values = list(valid_kwargs.values()) + [product_id]

            cursor = self.conn.cursor()
            cursor.execute(f'''
                UPDATE products SET {set_clause}, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', values)
            self.conn.commit()

            if cursor.rowcount > 0:
                return True, "更新成功！"
            return False, "未找到该产品"
        except Exception as e:
            return False, f"更新失败: {str(e)}"

    def delete_product(self, product_id):
        """删除产品"""
        try:
            cursor = self.conn.cursor()
            # 检查是否有关联订单（兼容新旧表结构）
            try:
                cursor.execute(
                    'SELECT COUNT(*) FROM orders WHERE product_name = '
                    '(SELECT product_name_cn FROM products WHERE id = ?)',
                    (product_id,))
            except:
                cursor.execute('SELECT COUNT(*) FROM orders WHERE product_id = ?', (product_id,))
                
            if cursor.fetchone()[0] > 0:
                return False, "该产品存在关联订单，无法删除！"

            cursor.execute('DELETE FROM products WHERE id = ?',
                          (product_id,))
            self.conn.commit()
            return True, "删除成功！" if cursor.rowcount > 0 else "未找到该产品"
        except Exception as e:
            return False, f"删除失败: {str(e)}"

    def get_all_products(self):
        """获取所有产品列表"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM products ORDER BY created_at DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]

    def get_product_by_name(self, name):
        """根据名称获取产品（支持中文名/英文名查找）"""
        cursor = self.conn.cursor()
        # 先按中文名找
        cursor.execute(
            'SELECT * FROM products WHERE product_name_cn = ?', (name,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        # 再按英文名找
        cursor.execute(
            'SELECT * FROM products WHERE product_name_en = ?', (name,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_product_by_id(self, product_id):
        """根据ID获取单个产品详情"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_product_names(self):
        """获取所有产品名称列表（用于下拉框，显示中文名）"""
        cursor = self.conn.cursor()
        # 兼容新旧表结构
        try:
            cursor.execute(
                'SELECT DISTINCT product_name_cn FROM products ORDER BY product_name_cn')
            return [row[0] for row in cursor.fetchall() if row[0]]
        except:
            cursor.execute(
                'SELECT DISTINCT product_name FROM products ORDER BY product_name')
            return [row[0] for row in cursor.fetchall()]
    
    def search_products(self, keyword='', filters=None):
        """搜索产品（支持多条件筛选）"""
        cursor = self.conn.cursor()
        query = '''
            SELECT * FROM products WHERE 1=1
        '''
        params = []
        
        if keyword:
            query += ''' AND (
                product_name_cn LIKE ? OR 
                product_name_en LIKE ? OR
                category LIKE ?
            )'''
            params.extend([f'%{keyword}%'] * 3)
        
        if filters:
            if filters.get('sphere_size'):
                query += ' AND sphere_size = ?'
                params.append(filters['sphere_size'])
            if filters.get('surface_type'):
                query += ' AND surface_type = ?'
                params.append(filters['surface_type'])
            if filters.get('light_type'):
                query += ' AND light_type = ?'
                params.append(filters['light_type'])
        
        query += ' ORDER BY created_at DESC'
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    # ==================== 订单操作 ====================

    def generate_order_no(self):
        """生成唯一订单号"""
        date_prefix = datetime.now().strftime('%Y%m%d')
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT MAX(id) FROM orders WHERE order_no LIKE ?
        ''', (f'ORD{date_prefix}%',))

        max_id = cursor.fetchone()[0]
        seq = (max_id or 0) + 1
        return f"ORD{date_prefix}{seq:04d}"

    def add_order(self, order_data):
        """添加新订单"""
        try:
            # 获取成本价
            product_info = self.get_product_by_name(order_data['product_name'])
            cost_price = product_info['cost_price'] if product_info else 0

            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO orders (
                    order_no, customer_name, product_name, quantity,
                    unit_price, cost_price, order_date, status,
                    payment_method, remark
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                order_data.get('order_no') or self.generate_order_no(),
                order_data['customer_name'],
                order_data['product_name'],
                order_data['quantity'],
                order_data['unit_price'],
                cost_price,
                order_data.get('order_date',
                              datetime.now().strftime('%Y-%m-%d')),
                order_data.get('status', '已完成'),
                order_data.get('payment_method', '现金'),
                order_data.get('remark', '')
            ))

            # 更新客户统计信息
            self._update_customer_stats(order_data['customer_name'])

            self.conn.commit()
            return True, "订单录入成功！"
        except sqlite3.IntegrityError:
            return False, "订单号重复，请重新生成！"
        except Exception as e:
            return False, f"订单录入失败: {str(e)}"

    def _update_customer_stats(self, customer_name):
        """更新客户统计信息"""
        cursor = self.conn.cursor()

        # 检查客户是否存在
        cursor.execute(
            'SELECT id FROM customers WHERE customer_name = ?',
            (customer_name,))
        customer = cursor.fetchone()

        # 计算该客户的订单统计
        cursor.execute('''
            SELECT COUNT(*) as order_count, SUM(total_amount) as total_amount,
                   MIN(order_date) as first_date, MAX(order_date) as last_date
            FROM orders WHERE customer_name = ?
        ''', (customer_name,))
        stats = cursor.fetchone()

        if not customer:
            # 新客户，插入记录
            cursor.execute('''
                INSERT INTO customers 
                (customer_name, total_orders, total_amount, 
                 first_order_date, last_order_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (customer_name, stats[0], stats[1], stats[2], stats[3]))
        else:
            # 更新现有客户
            cursor.execute('''
                UPDATE customers SET
                total_orders = ?, total_amount = ?,
                first_order_date = ?, last_order_date = ?,
                updated_at = CURRENT_TIMESTAMP
                WHERE customer_name = ?
            ''', (stats[0], stats[1], stats[2], stats[3],
                  customer_name))

    def get_all_orders(self, filters=None):
        """获取订单列表，支持筛选"""
        cursor = self.conn.cursor()

        base_query = '''
            SELECT o.*, p.category 
            FROM orders o 
            LEFT JOIN products p ON o.product_name = p.product_name_cn
        '''

        conditions = []
        params = []

        if filters:
            if filters.get('customer_name'):
                conditions.append("o.customer_name LIKE ?")
                params.append(f"%{filters['customer_name']}%")

            if filters.get('product_name'):
                conditions.append("o.product_name LIKE ?")
                params.append(f"%{filters['product_name']}%")

            if filters.get('date_from'):
                conditions.append("o.order_date >= ?")
                params.append(filters['date_from'])

            if filters.get('date_to'):
                conditions.append("o.order_date <= ?")
                params.append(filters['date_to'])

            if filters.get('status'):
                conditions.append("o.status = ?")
                params.append(filters['status'])

        if conditions:
            base_query += " WHERE " + " AND ".join(conditions)

        base_query += " ORDER BY o.created_at DESC"

        cursor.execute(base_query, params)
        return [dict(row) for row in cursor.fetchall()]

    def get_order_by_id(self, order_id):
        """根据ID获取单个订单详情"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT o.*, p.category 
            FROM orders o 
            LEFT JOIN products p ON o.product_name = p.product_name_cn
            WHERE o.id = ?
        ''', (order_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_order_status(self, order_id, status):
        """更新订单状态"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (status, order_id))
            self.conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"更新订单状态失败: {e}")
            return False

    def delete_order(self, order_id):
        """删除订单"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM orders WHERE id = ?', (order_id,))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"删除订单失败: {e}")
            return False

    # ==================== 统计查询 ====================

    def get_sales_summary(self, date_from=None, date_to=None):
        """销售汇总统计"""
        cursor = self.conn.cursor()

        query = '''
            SELECT 
                COUNT(*) as total_orders,
                COALESCE(SUM(total_amount), 0) as total_sales,
                COALESCE(SUM(profit), 0) as total_profit,
                COALESCE(AVG(total_amount), 0) as avg_amount,
                COALESCE(SUM(quantity), 0) as total_quantity
            FROM orders WHERE 1=1
        '''
        params = []

        if date_from:
            query += " AND order_date >= ?"
            params.append(date_from)
        if date_to:
            query += " AND order_date <= ?"
            params.append(date_to)

        cursor.execute(query, params)
        return dict(cursor.fetchone())

    def get_daily_sales(self, days=30):
        """每日销售额统计（用于图表）"""
        cursor = self.conn.cursor()
        cursor.execute(f'''
            SELECT 
                order_date,
                COUNT(*) as order_count,
                SUM(total_amount) as sales,
                SUM(profit) as profit
            FROM orders
            WHERE order_date >= date('now', '-{days} days')
            GROUP BY order_date
            ORDER BY order_date ASC
        ''')
        return [dict(row) for row in cursor.fetchall()]

    def get_product_sales_ranking(self, limit=10):
        """产品销量排行"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT 
                product_name,
                SUM(quantity) as total_qty,
                SUM(total_amount) as total_sales,
                SUM(profit) as total_profit,
                AVG(unit_price) as avg_price,
                COUNT(*) as order_count
            FROM orders
            GROUP BY product_name
            ORDER BY total_sales DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_customer_ranking(self, limit=10):
        """客户购买排行"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT 
                customer_name,
                COUNT(*) as order_count,
                SUM(total_amount) as total_amount,
                AVG(total_amount) as avg_amount
            FROM orders
            GROUP BY customer_name
            ORDER BY total_amount DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]

    def get_monthly_trend(self, months=12):
        """月度趋势分析"""
        cursor = self.conn.cursor()
        cursor.execute(f'''
            SELECT 
                strftime('%Y-%m', order_date) as month,
                COUNT(*) as order_count,
                SUM(total_amount) as sales,
                SUM(profit) as profit,
                SUM(quantity) as qty
            FROM orders
            WHERE order_date >= date('now', '-{months} months')
            GROUP BY strftime('%Y-%m', order_date)
            ORDER BY month ASC
        ''')
        return [dict(row) for row in cursor.fetchall()]

    def get_category_distribution(self):
        """分类销售额分布"""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT 
                COALESCE(p.category, '未分类') as category,
                COUNT(o.id) as order_count,
                SUM(o.total_amount) as sales,
                SUM(o.profit) as profit
            FROM orders o
            LEFT JOIN products p ON o.product_name = p.product_name_cn
            GROUP BY category
            ORDER BY sales DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            print("[OK] 数据库连接已关闭")


if __name__ == "__main__":
    # 测试数据库
    db = DatabaseManager(":memory:")
    print("\n=== 数据库测试 ===")

    # 测试添加产品
    result, msg = db.add_product("测试商品", "电子", 100.00, "个",
                                "这是一个测试商品")
    print(f"添加产品: {msg}")

    # 测试查询产品
    products = db.get_all_products()
    print(f"产品列表: {len(products)} 个产品")

    db.close()
