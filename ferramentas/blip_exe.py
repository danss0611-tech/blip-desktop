"""Ponto de entrada do executável (o PyInstaller precisa de um script, não de `-m`)."""
from blip_desktop.app import main

raise SystemExit(main())
