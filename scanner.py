import tempfile, os

from PIL import Image as PILImage

from wia_scan import (
    get_device_manager,
    connect_device,
    print_device_properties,
    print_wia_image_debug,
    WIA_COMMAND_TAKE_PICTURE,
    WIA_FORMAT_BMP,
)

device_manager = get_device_manager()


def _device_parameters(device_info):
    def fix_name(name):
        return name.replace(" ", "_").replace("(", "").replace(")", "").lower()

    props = {
        fix_name(property_.Name): property_.Value
        for property_ in device_info.Properties
    }
    # props[fix_name("DeviceID")] = device_info.DeviceID
    return props


def _find_device(name):
    for device_info in _list_devices():
        props = _device_parameters(device_info)
        for src in ["name", "description", "unique_device_id"]:
            if name in props.get(src):
                return device_info
    return None


def _list_devices():
    for item_index in range(1, device_manager.DeviceInfos.Count + 1):
        device_info = device_manager.DeviceInfos(item_index)
        # print(f"Device {item_index}")
        # for property_ in device_info.Properties:
        #     print(f"\t{property_.Name}: {property_.Value}")
        yield device_info


def _user_prompt_device():
    print("Select device:")
    devices = list(_list_devices())
    for i, device_info in enumerate(devices):
        props = _device_parameters(device_info)
        print(f"\t{i + 1}: {props['name']} ({props['description']})")

    while True:
        try:
            choice = input("Enter number [default: 1]: ")
            if choice == "":
                return devices[0]
            choice = int(choice)
            if 1 <= choice <= len(devices):
                return devices[choice - 1]
            print(f"Answer outside of valid range, valid range is {len(devices)}")
        except ValueError:
            print("Could not understand answer, please try again")


def _wia_image2pil(wia_image):
    with tempfile.TemporaryDirectory(prefix="image_scanner-") as tmpdir:
        tmp_file_name = os.path.join(tmpdir, "tmp.bmp")
        wia_image.SaveFile(tmp_file_name)
        pillow_image_file = PILImage.open(tmp_file_name)
        pillow_image = pillow_image_file.copy()
        pillow_image_file.close()
        return pillow_image


class Scanner:
    def __init__(self, name):
        if not name:
            raise ValueError("name cannot be empty")
        self._device_info = _find_device(name)
        if not self._device_info:
            raise ValueError(f"Device {name} not found")
        self._device = connect_device(
            device_manager, self._device_info.DeviceID, quiet=True
        )
        # print_device_properties(self._device)

    def start_scan(self, dpi=200, grayscale=False):
        device = self._device
        device.Properties("Horizontal Resolution").Value = dpi
        device.Properties("Vertical Resolution").Value = dpi
        device.Properties("Data Type").Value = 2 if grayscale else 3

        for command in device.Commands:
            if command.CommandID == WIA_COMMAND_TAKE_PICTURE:
                device.ExecuteCommand(WIA_COMMAND_TAKE_PICTURE)
        wia_image = device.Transfer(WIA_FORMAT_BMP)
        # print_wia_image_debug(wia_image)
        image = _wia_image2pil(wia_image)
        return image

    @staticmethod
    def user_prompt_device():
        dev = _user_prompt_device()
        return _device_parameters(dev)["name"]


if __name__ == "__main__":
    for device_info in _list_devices():
        for name, value in _device_parameters(device_info).items():
            print(f"{name}: {value}")
