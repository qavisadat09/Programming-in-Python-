

from gui import LifeLinkApp
from manager import DonorManager


def main():
    app = LifeLinkApp(DonorManager())
    app.mainloop()


if __name__ == "__main__":
    main()
