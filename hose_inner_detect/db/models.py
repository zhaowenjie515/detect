import json
from pathlib import Path

from playhouse.signals import Model
from peewee import SQL, DatabaseProxy, SqliteDatabase, Model, IntegerField, CharField, AutoField, BooleanField, BlobField, DecimalField

from db.product_config import CameraConfig, ProductConfig


database_proxy = DatabaseProxy()  # 数据库代理，便于子线程创建数据库连接
# 创建默认数据库连接
database = SqliteDatabase(str(Path("db\database.db")))
database_proxy.initialize(database)


# 基础模型类
class BaseModel(Model):
    class Meta:
        database = database_proxy


class Config(BaseModel):
    id = AutoField()  # 自增主键
    host = CharField(max_length=50, default="localhost", constraints=[SQL("NOT NULL")])
    port = IntegerField(default=8000, constraints=[SQL("NOT NULL")])
    camera_host1 = CharField(max_length=50, default="")
    localhost1 = CharField(max_length=50, default="")
    camera_host2 = CharField(max_length=50, default="")
    localhost2 = CharField(max_length=50, default="")
    is_full_show = BooleanField(default=False)
    save_ok = BooleanField(default=False)
    sort_num = IntegerField(constraints=[SQL("NOT NULL")], default=2)
    sort_delay = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    grab_delay = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    warn_max = IntegerField(constraints=[SQL("NOT NULL")], default=10)

    class Meta:
        table_name = "config"


class Product(BaseModel):
    id = AutoField()  # 自增主键
    state = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    name = CharField(constraints=[SQL("NOT NULL")])
    code = CharField(constraints=[SQL("NOT NULL")])
    length = DecimalField(constraints=[SQL("NOT NULL")], default=0)
    diameter = DecimalField(constraints=[SQL("NOT NULL")], default=0)
    total = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    ng_nums = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    hd_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    jd_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    gtkh_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    slbz_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    bm_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    dl_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    jh_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    zz_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    hfbx_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    gw_num = IntegerField(constraints=[SQL("NOT NULL")], default=0)

    class Meta:
        table_name = "products"


class Parameter(BaseModel):
    id = AutoField()  # 自增主键
    product_id = IntegerField(constraints=[SQL("NOT NULL")], default=0)
    distance = IntegerField(default=15, constraints=[SQL("NOT NULL")])
    template = CharField(constraints=[SQL("NOT NULL")])
    hd_area = DecimalField(constraints=[SQL("NOT NULL")], default=1.0)
    hfbx_enable = BooleanField(default=False)
    match_thres = DecimalField(constraints=[SQL("NOT NULL")], default=0.7)
    gw_enable = BooleanField(default=False)
    camera1_config = BlobField(default=b"")
    camera2_config = BlobField(default=b"")

    @property
    def productConfig(self):
        productConfig = ProductConfig(
            template=self.template,
            hd_area=self.hd_area,
            hfbx_enable=self.hfbx_enable,
            match_thres=self.match_thres,
            gw_enable=self.gw_enable,
            distance=self.distance,
        )
        return productConfig

    @productConfig.setter
    def set_productConfig(self, config: ProductConfig):
        self.template = config.template
        self.hd_area = config.hd_area
        self.hfbx_enable = config.hfbx_enable
        self.match_thres = config.match_thres
        self.gw_enable = config.gw_enable
        self.distance = config.distance

    @property
    def cameraConfig(self):
        return CameraConfig.from_json(self.camera_config)

    @cameraConfig.setter
    def set_cameraConfig(self, config: CameraConfig):
        self.camera_config = config.to_json()

    class Meta:
        table_name = "parameter"

# 创建表（如果不存在）
def create_tables():
    with database:
        database.create_tables([Config, Product])
