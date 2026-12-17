from darkguard.ui import DarkGuardApp

if __name__ == "__main__":
    app = DarkGuardApp()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()
