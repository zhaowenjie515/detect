from core.services.db_service import DBService
from models.models import PackingDetail as Products
from models.product_config import ProductConfig
from views.vvms.base_vm import BaseViewModel

if __name__ == "__main__":
    q: Products = DBService.get_active_product()

    q.name = q.name + "123"
    # q.product_configs[0].not_detect_rect = []
    a = q.product_configs
    a[0].not_detect_rect = []
    q.product_configs = a

    print(q.name)
    print(q.product_configs[0].not_detect_rect)
    # DBService.update_product(q)
    # print(q.product_configs[0].not_detect_rect)
    # DBService.update_product(q)
    # print(q.product_configs[0].not_detect_rect)
    # DBService.update_product(q)
