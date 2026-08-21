"""Static reference data: diagnostic dial codes and reboot targets."""

# Diagnostic / service dial codes grouped by brand. These are publicly known
# service codes technicians dial in the phone dialer to open engineering menus.
DIAL_CODES = {
    "Xiaomi": [
        ("Xiaomi Qualcomm", "*#*#717717#*#*  /  *#*#13491#*#*"),
        ("Xiaomi New Diag", "*#*#726426364#*#*"),
        ("Hardware Test", "*#*#64663#*#*"),
        ("CIT Test", "*#*#6484#*#*"),
    ],
    "Vestel Qualcomm": [
        ("Diag Code", "*#20081111#"),
    ],
    "OnePlus": [
        ("EngineerMode", "*#801#"),
        ("Diag / RNDIS switch", "*#8011#  (Rndis, diag switch = ON)"),
    ],
    "Meizu": [
        ("Diag Code", "*#*#88#*#*"),
    ],
    "Huawei": [
        ("Diag Code", "*#*#2846579#*#*"),
        ("Project Menu", "*#*#2846579159#*#*"),
    ],
    "Vivo": [
        ("Quality/Debug port", "*#558#"),
    ],
    "Infinix / Tecno": [
        ("Diag Code", "*#*#7878#*#*  /  *#*#8787#*#*"),
        ("Enable USB Debug", "*#*#49#*#*"),
    ],
    "RedMagic": [
        ("Diag Code", "*#7678#"),
    ],
    "General Android": [
        ("Full Info", "*#*#4636#*#*"),
        ("Factory Test (Samsung)", "*#0*#"),
        ("IMEI", "*#06#"),
    ],
}

# Reboot targets exposed in the "Reboot Options" menu.
REBOOT_TARGETS = [
    ("System", ""),
    ("Recovery", "recovery"),
    ("Bootloader / Fastboot", "bootloader"),
    ("Fastbootd (userspace)", "fastboot"),
    ("Sideload", "sideload"),
    ("EDL (9008) *supported models*", "edl"),
]

# Brand tabs replicated from the reference layout.
BRANDS = [
    "Xiaomi", "Qualcomm", "Huawei", "Oppo/Realme", "MediaTek",
    "Samsung", "Vivo", "Unisoc", "Rockchip", "Google (Pixel)",
]
