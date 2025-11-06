import asyncio
from flet import (
    Page,
    Row,
    Column,
    Text,
    TextField,
    ElevatedButton,
    OutlinedButton,
    ProgressBar,
    ProgressRing,
    Container,
    AlertDialog,
    padding,
    MainAxisAlignment,
    CrossAxisAlignment,
    VerticalDivider,
)


class CountdownTimer:
    def __init__(self, page: Page, name: str, start_seconds: int = 60):
        self.page = page
        self.name = name
        self.start_seconds = int(start_seconds)
        self.remaining = int(start_seconds)
        self._running = False
        self._task = None

        self.start_input = TextField(value=str(self.start_seconds), width=120, label="Start (s)")
        self.start_button = ElevatedButton(text="Start", on_click=self.start)
        self.pause_button = OutlinedButton(text="Pause", on_click=self.pause, disabled=True)
        self.reset_button = OutlinedButton(text="Reset", on_click=self.reset)
        self.time_label = Text(self._format_time(self.remaining), size=28)
        self.progress = ProgressBar(width=300, value=self._progress_value())
        self.ring = ProgressRing(width=80, height=80, value=self._progress_value())

        
        self.view = Column(
            [
                Row([self.start_input, self.start_button, self.pause_button, self.reset_button]),
                Row([self.time_label, self.ring], alignment="center"),
                self.progress,
            ],
            tight=True,
            spacing=20,
        )

    def _format_time(self, seconds: int) -> str:
        """Format seconds to MM:SS."""
        if seconds < 0:
            seconds = 0
        m = seconds // 60
        s = seconds % 60
        return f"{m:02d}:{s:02d}"

    def _progress_value(self) -> float:
        """Return a float between 0 and 1 for the progress bar."""
        if self.start_seconds <= 0:
            return 0.0
        return max(0.0, min(1.0, (self.start_seconds - self.remaining) / self.start_seconds))

    # --------------------
    # Control button logic
    # --------------------
    def start(self, e=None):
        try:
            v = int(self.start_input.value)
            if v <= 0:
                v = 1
        except Exception:
            v = self.start_seconds

        if not self._running and self.remaining == self.start_seconds:
            self.start_seconds = v
            self.remaining = v

        if not self._running:
            self._running = True
            
            self._task = self.page.run_task(self._run)
        self._update_ui()

    def pause(self, e=None):
        self._running = False
        self._update_ui()

    def reset(self, e=None):
        self._running = False
        try:
            self.remaining = int(self.start_input.value)
        except ValueError:
            self.remaining = self.start_seconds
        self.start_seconds = int(self.remaining)
        self._update_ui()

    async def _run(self):
        try:
            while self._running and self.remaining > 0:
                await asyncio.sleep(1)
                if not self._running:
                    break
                self.remaining -= 1
                self._update_ui()

            if self.remaining <= 0:
                self._running = False
                self.remaining = 0
                self._update_ui()
                await self._show_finished_popup()
        except asyncio.CancelledError:
            pass

    def _update_ui(self):
        self.start_button.disabled = self._running
        self.pause_button.disabled = not self._running
        self.time_label.value = self._format_time(self.remaining)
        p = self._progress_value()
        self.progress.value = p
        self.ring.value = p

        self.start_button.update()
        self.pause_button.update()
        self.reset_button.update()
        self.time_label.update()
        self.progress.update()
        self.ring.update()

    async def _show_finished_popup(self):
        """Show alert when timer finishes."""
        dlg = AlertDialog(title=Text(f"{self.name} finished!"), on_dismiss=lambda e: None)
        self.page.dialog = dlg
        dlg.open = True
        self.page.update()


def main(page: Page):
    page.title = "Multi Countdown Timer"
    page.padding = 20

    timers = [CountdownTimer(page, f"Timer {i+1}", start_seconds=60 * (i + 1)) for i in range(3)]
    current_index = {"i": 0}

    def show_timer(index: int):
        current_index["i"] = index
        center.controls.clear()
        title_text.value = f"{timers[index].name}"
        center.controls.append(timers[index].view)
        for i, b in enumerate(nav_buttons):
            b.disabled = i == index
            b.update()
        title_text.update()
        center.update()

    nav_buttons = []
    for i in range(3):
        b = ElevatedButton(text=f"Timer {i+1}", on_click=lambda e, idx=i: show_timer(idx))
        nav_buttons.append(b)

    left_nav = Column([Text("Navigation", size=16), *nav_buttons], spacing=10, width=140)
    title_text = Text(timers[0].name, size=20)
    center = Column([timers[0].view], alignment=MainAxisAlignment.START, tight=True, spacing=20)

    content = Row(
        [
            Container(left_nav, padding=padding.only(right=10)),
            VerticalDivider(width=1),
            Column([title_text, center], expand=True),
        ],
        alignment=MainAxisAlignment.START,
        vertical_alignment=CrossAxisAlignment.START,
    )

    page.add(content)
    show_timer(0)


if __name__ == "__main__":
    import flet
    flet.app(target=main)