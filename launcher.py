"""Start the Windows build. The game itself is in main.py; this file also works with Python."""
import sys, tempfile, traceback
from pathlib import Path
log = Path(tempfile.gettempdir()) / "LastLight_Q3_Final.log"
if getattr(sys, 'frozen', False):
    sys.stdout = sys.stderr = log.open('w', encoding='utf-8', buffering=1)
try:
    import main
    main.main()
except Exception:
    traceback.print_exc()
    if getattr(sys, 'frozen', False) and '--smoke-test' not in sys.argv:
        import ctypes
        ctypes.windll.user32.MessageBoxW(0, 'The game could not open. You can find the error details here: '+str(log), 'Last Light', 16)
    raise SystemExit(1)
