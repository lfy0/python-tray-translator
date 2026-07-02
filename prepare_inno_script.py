import os


def main():
    script_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "installer",
        "TrayTranslator.iss",
    )
    with open(script_path, "r", encoding="utf-8-sig") as f:
        content = f.read()
    with open(script_path, "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(content)
    print(script_path)


if __name__ == "__main__":
    main()
