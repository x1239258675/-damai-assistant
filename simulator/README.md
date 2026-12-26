# 离线模拟测试

本目录是独立 Python 模型，不连接大麦、不操作手机、不发送网络请求、不产生订单。

## 运行
在仓库根目录执行：
```sh
python -m unittest discover -s simulator -v
```

GitHub Actions: [Offline simulator tests](../actions/workflows/simulator-tests.yml)

## 覆盖范围
14 项测试：场次、票档、加载、繁忙提示、重试上限、验证码暂停、排队保护、提示消失、未知弹窗、订单不匹配、订单匹配、支付暂停、快速事件、长序列。

## 限制
这些测试验证独立模拟模型，不验证 Android 无障碍服务、真实页面、真实定时器、内存或设备兼容性。长序列测试不是 30 分钟实机压力测试。未生成 APK。需要 Android 工程与设备测试才能验证实际应用。
