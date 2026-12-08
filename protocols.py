"""Educational byte-level models. These are simulations, not hardware drivers."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Trace:
    log: str
    lanes: dict[str, list[int]]
    unit: str


def bits(value: int, lsb_first: bool = False) -> list[int]:
    if not 0 <= value <= 255:
        raise ValueError('Expected an unsigned byte (0–255).')
    result = [(value >> i) & 1 for i in range(7, -1, -1)]
    return result[::-1] if lsb_first else result


def uart_frame(value: int, parity: str = 'None', stop: int = 1) -> list[int]:
    if parity not in ('None', 'Even', 'Odd') or stop not in (1, 2):
        raise ValueError('Invalid UART configuration.')
    data = bits(value, True)
    check = [] if parity == 'None' else [(sum(data) + (parity == 'Odd')) % 2]
    return [0, *data, *check, *([1] * stop)]


def uart(payload: bytes, baud: int = 9600, parity: str = 'None', stop: int = 1) -> Trace:
    if baud <= 0 or not payload:
        raise ValueError('Enter data and a positive baud rate.')
    frames = [uart_frame(b, parity, stop) for b in payload]
    tx = [1, *[bit for f in frames for bit in f], 1]
    lines = [f'UART | {baud} baud | 8 data bits | {parity} parity | {stop} stop bit(s)',
             'Transmission order: start, data (LSB first), parity if enabled, stop.']
    lines += [f'0x{b:02X} ({b:08b})  →  {" ".join(map(str, f))}' for b, f in zip(payload, frames)]
    lines.append(f'Transmission duration (excluding idle): {1000*sum(map(len, frames))/baud:.3f} ms')
    return Trace('\n'.join(lines), {'TX': tx}, 'bit periods')


def spi(tx: bytes, rx: bytes, mode: int = 0, lsb_first: bool = False) -> Trace:
    if not tx or len(tx) != len(rx) or mode not in range(4):
        raise ValueError('SPI requires equal nonempty TX/RX lengths and mode 0–3.')
    cpol, cpha = mode // 2, mode % 2
    lanes = {'CS (active low)': [1], 'SCLK': [cpol], 'MOSI': [0], 'MISO': [0]}
    last_mosi = last_miso = 0
    def add(cs, clk, mosi, miso):
        for name, value in zip(lanes, (cs, clk, mosi, miso)):
            lanes[name].append(value)
    add(0, cpol, 0, 0)
    for a, b in zip(tx, rx):
        for mosi, miso in zip(bits(a, lsb_first), bits(b, lsb_first)):
            if cpha == 0:
                add(0, cpol, mosi, miso)
                add(0, 1-cpol, mosi, miso)
            else:
                # Hold the previous data through the setup phase; launch on leading edge.
                add(0, cpol, last_mosi, last_miso)
                add(0, 1-cpol, mosi, miso)
            last_mosi, last_miso = mosi, miso
    add(0, cpol, last_mosi, last_miso)
    add(1, cpol, last_mosi, last_miso)
    lines = [f'SPI mode {mode} | CPOL={cpol} | CPHA={cpha} | {"LSB" if lsb_first else "MSB"} first',
             f'Sampling: {"leading" if cpha == 0 else "trailing"} clock edge.',
             'CS asserted; full-duplex transfer.']
    lines += [f'MOSI 0x{a:02X}  ⇄  MISO 0x{b:02X}' for a,b in zip(tx,rx)]
    lines.append('CS released.')
    return Trace('\n'.join(lines), lanes, 'half-clock steps (schematic)')


def i2c(payload: bytes, address: int = 0x48, ack: bool = True) -> Trace:
    if not payload or not 0x08 <= address <= 0x77:
        raise ValueError('Enter data and a non-reserved 7-bit address (0x08–0x77).')
    lanes = {'SCL': [1], 'SDA': [1]}
    def add(scl, sda):
        lanes['SCL'].append(scl); lanes['SDA'].append(sda)
    add(1, 0)  # START
    wire_address = address << 1  # write
    lines = [f'I²C write | 7-bit address 0x{address:02X}', 'START', f'Address + W: {wire_address:08b}']
    def send(value, ninth):
        for bit in [*bits(value), ninth]:
            add(0, lanes['SDA'][-1]); add(0, bit); add(1, bit); add(0, bit)
    send(wire_address, int(not ack))
    lines.append('ACK' if ack else 'NACK — address not acknowledged; aborting')
    if ack:
        for b in payload:
            send(b, 0)
            lines.append(f'Data: 0x{b:02X} ({b:08b}) | ACK')
    add(0, 0); add(1, 0); add(1, 1)  # STOP
    lines.append('STOP')
    return Trace('\n'.join(lines), lanes, 'schematic time steps')
