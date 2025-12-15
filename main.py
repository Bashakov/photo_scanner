from scanner import Scanner
from config import Config


def get_device_with_prompt(config):
    while True:
        try:
            scanner = Scanner(config.scanner_name)
            return scanner
        except ValueError:
            print(f"Device {config.scanner_name} not found")
            name = Scanner.user_prompt_device()
            config.scanner_name = name
        

if __name__ == '__main__':
    config = Config()
    scanner = get_device_with_prompt(config)
    image = scanner.start_scan(dpi=config.dpi, grayscale=False)
    print(image.size)
    image.save("test.jpg", "jpeg", quality=95)

    