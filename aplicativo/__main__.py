"""Punto de entrada: ``python -m aplicativo [--puerto N] [--sin-navegador]``."""
import argparse

from .servidor import ejecutar


def main():
    ap = argparse.ArgumentParser(description="Cuaderno de Campo: demostración local del Trabajo")
    ap.add_argument("--puerto", type=int, default=8765)
    ap.add_argument("--sin-navegador", action="store_true", help="no abrir el navegador al iniciar")
    a = ap.parse_args()
    if not 1024 <= a.puerto <= 65535:
        ap.error("el puerto debe estar entre 1024 y 65535")
    ejecutar(a.puerto, abrir=not a.sin_navegador)


if __name__ == "__main__":
    main()
