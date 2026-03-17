from django.urls import path

from . import views

urlpatterns = [
    # Core banking dashboard (root)
    path('', views.home, name='home'),

    # Cybersecurity demo navigation
    path('cyber/', views.cyber_home, name='cyber_home'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Vulnerability demos
    path('send', views.send_money, name='send'),
    path('buffer-overflow-demo/', views.buffer_overflow_demo, name='buffer_overflow_demo'),
    path('format-string-demo/', views.format_string_demo, name='format_string_demo'),
    path('arp-poisoning-demo/', views.arp_poisoning_demo, name='arp_poisoning_demo'),

    # New Port Scanner demo
    path('portscan/', views.port_scan, name='port_scan'),
    path('fuzz/', views.fuzz_test, name='fuzz_test'),
    path('auto_fuzz/', views.auto_fuzz, name='auto_fuzz'),

    # Banking dashboard for authenticated users
    path('bank-dashboard/', views.bank_dashboard, name='bank_dashboard'),
]
