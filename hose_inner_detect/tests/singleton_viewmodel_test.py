from views.vvms.config_vm import ConfigViewModel

vm: ConfigViewModel = ConfigViewModel.instance(1, 1)
vm.product_name.data = "adada"
vm = None
vm: ConfigViewModel = ConfigViewModel.instance(2, 2)
print(vm.product_id)
print(vm.product_name.data)
ConfigViewModel.instance().destory()
print(vm.product_id)
print(vm.product_name.data)
vm.destory()
vm = None
print(vm.product_id)
print(vm.product_name.data)
