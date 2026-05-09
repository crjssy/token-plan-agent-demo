from service import create_summary


def main() -> None:
    items = ["agent", "scanner", "report"]
    print(create_summary(items))


if __name__ == "__main__":
    main()

