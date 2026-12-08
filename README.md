# Communication Protocol Simulator

A desktop learning tool for visualizing the digital communication used in embedded systems. Enter data and explore UART, SPI and I²C transactions without connecting physical hardware.

## Features

- **UART:** 8-bit framing, LSB-first transmission, configurable baud rate, parity and stop bits; calculated frame duration.
- **SPI:** selectable modes 0–3 (CPOL/CPHA), bit order, full-duplex MOSI/MISO with configurable simulated response and active-low chip select.
- **I²C:** 7-bit write addresses, START/STOP, address ACK/NACK and data ACKs.
- Scrollable digital timing traces and byte-level transaction logs.

## Run locally

Python 3.10+ with Tkinter (included with most Windows/macOS Python installations; on Debian/Ubuntu install `python3-tk`). No pip dependencies.

```bash
python main.py
```

Try sending `A` with UART 9600 baud, even parity, one stop bit. Its data byte is `0x41`; the simulator shows the start bit, LSB-first data, parity bit and stop bit. Switch to SPI or I²C to compare how the same byte travels on each bus.

## Project structure

```text
main.py                 Entry point
gui.py                  Tkinter UI and logic traces
protocols.py            Independent protocol models
tests/test_protocols.py Unit tests
```

Run tests: `python -m unittest discover -s tests -v`.

## Scope

This is a teaching simulator, not a hardware driver, logic analyzer or cycle-accurate electrical model. SPI responses and I²C acknowledgement are simulated. I²C read transactions, clock stretching, arbitration and electrical rise/fall times are outside the scope. UTF-8 text is transmitted as bytes; inputs are limited to 64 bytes in the UI.

## Project background

This independently rewritten version revisits the original team project [Communication-Protocol-Simulator](https://github.com/chinmayibagali123-del/Communication-Protocol-Simulator). It preserves the educational goal while using new protocol models and a standard-library UI.

## Preview

![UART simulation screenshot](docs/simulator.png)
