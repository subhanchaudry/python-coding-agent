from functions.get_files_info import get_files_info
from textwrap import indent


def main():
    print("Result for current directory:")
    print(indent(get_files_info("calculator", "."), "  "))

    print("Result for 'pkg' directory:")
    print(indent(get_files_info("calculator", "pkg"), "  "))

    print("Result for '/bin' directory:")
    print(indent(get_files_info("calculator", "/bin"), "    "))

    print("Result for '../' directory:")
    print(indent(get_files_info("calculator", "../"), "    "))


if __name__ == "__main__":
    main()