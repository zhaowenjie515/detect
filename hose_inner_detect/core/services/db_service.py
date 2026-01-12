from sqlite3 import DatabaseError
from peewee import DoesNotExist, JOIN
from db.models import Config, Product,Parameter, database as db


class DBService:

    @staticmethod
    def get_active_product():
        """获取当前激活的产品"""
        try:
            return Product.get(Product.state == 1)
        except DoesNotExist:
            return None

    @staticmethod
    def get_product_by_id(product_id: int, prefix: int):
        """获取指定ID的产品"""
        try:
            return (
                Product.select(Product, Parameter)
                .join(Parameter, join_type=JOIN.LEFT_OUTER, on=(Product.id == Parameter.product_id))
                .where((Product.id == product_id) & ((Parameter.prefix == prefix) | (Parameter.id.is_null())))
                .order_by(Product.id.desc(), Parameter.prefix.asc())
                .get()
            )
        except DoesNotExist:
            return None

    @staticmethod
    def get_products(keyword: str = ""):
        """获取所有产品"""
        try:
            query = Product.select(Product, Parameter).join(Parameter, join_type=JOIN.LEFT_OUTER, on=(Product.id == Parameter.product_id)).order_by(Product.id.desc())

            if keyword:
                query = query.where((Product.name.contains(keyword)) | (Product.code.contains(keyword)))
            datas = list(query.iterator())
            groups = list(zip(datas[::2], datas[1::2]))
            return groups
        except DoesNotExist:
            return None

    @staticmethod
    def update_detect_num(id: int, total: int, ng_nums: int, hd_num: int, jd_num: int, gtkh_num: int, slbz_num: int, bm_num: int, dl_num: int, jh_num: int, zz_num: int, hf_num: int, gw_num: int):
        """更新检测次数"""
        Product.update(total=total, ng_nums=ng_nums, hd_num=hd_num, jd_num=jd_num, gtkh_num=gtkh_num, slbz_num=slbz_num, bm_num=bm_num, dl_num=dl_num, jh_num=jh_num, zz_num=zz_num, hf_num=hf_num, gw_num=gw_num).where(Product.id == id).execute()

    @staticmethod
    def update_anomalib_enable(id: int, enable: bool):
        """更新检测次数"""
        Product.update(anomalib_enable=enable).where(Product.id == id).execute()

    @staticmethod
    @db.atomic()
    def change_active_product(id: int):
        """更新检测次数"""
        Product.update(state=0).where(Product.state == 1).execute()
        Product.update(state=1).where(Product.id == id).execute()

    @staticmethod
    def get_config():
        """获取配置"""
        try:
            return Config.get()
        except DoesNotExist:
            return None

    @staticmethod
    def update_config(tcp_ip, tcp_port, localhost1, localhost2, camera_ip1, camera_ip2, full_show, save_ok, sort_num, sort_delay, grab_delay):
        """更新配置"""
        try:
            return Config.update(
                host=tcp_ip,
                port=int(tcp_port),
                localhost=localhost1,
                localhost2=localhost2,
                camera_host1=camera_ip1,
                camera_host2=camera_ip2,
                full_show=bool(full_show),
                save_ok=bool(save_ok),
                sort_num=sort_num,
                sort_delay=sort_delay,
                grab_delay=grab_delay,
            ).execute()
        except DoesNotExist:
            return None

    @staticmethod
    def get_tcp_info():
        """获取TCP配置"""
        try:
            return Config.select(Config.host, Config.port, Config.sort_num, Config.sort_delay).get()
        except DoesNotExist:
            return None

    @staticmethod
    def is_product_code_exist(product_code: str):
        """判断产品编码是否存在"""
        try:
            return Product.select().where(Product.code == product_code).exists()
        except DatabaseError as e:
            return False
