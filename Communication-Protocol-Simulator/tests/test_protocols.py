import unittest
from protocols import bits, uart_frame, uart, spi, i2c

class ProtocolTests(unittest.TestCase):
    def test_uart_order(self):
        self.assertEqual(uart_frame(0x41), [0,1,0,0,0,0,0,1,0,1])
    def test_uart_parity(self):
        self.assertEqual(uart_frame(1,'Even',2)[-3:], [1,1,1])
        self.assertEqual(uart_frame(1,'Odd')[-2:], [0,1])
        self.assertIn('1.042 ms',uart(b'A').log)
    def test_spi_modes(self):
        for mode in range(4):
            t=spi(b'A',b'\xa5',mode)
            self.assertEqual(t.lanes['SCLK'][0],mode//2)
            self.assertEqual(t.lanes['CS (active low)'][0],1)
            self.assertEqual(t.lanes['CS (active low)'][-1],1)
            self.assertIn(0,t.lanes['CS (active low)'])
            self.assertEqual(len(set(map(len,t.lanes.values()))),1)
            # Sample on leading (CPHA=0) or trailing (CPHA=1) clock transitions.
            clk=t.lanes['SCLK']; cs=t.lanes['CS (active low)']; samples=[]
            edge_level=(1-mode//2) if mode%2==0 else mode//2
            for i in range(1,len(clk)):
                if cs[i]==0 and clk[i]!=clk[i-1] and clk[i]==edge_level:
                    samples.append(t.lanes['MOSI'][i])
            self.assertEqual(samples,bits(0x41))
    def test_i2c(self):
        t=i2c(b'A',0x48); self.assertIn('10010000',t.log); self.assertIn('Data: 0x41',t.log)
        self.assertEqual(t.lanes['SCL'][-1],1); self.assertEqual(t.lanes['SDA'][-1],1)
        self.assertNotIn('Data:',i2c(b'A',ack=False).log)
    def test_invalid(self):
        for fn in (lambda: bits(256),lambda: uart(b''),lambda: spi(b'a',b'',0),lambda:i2c(b'a',0)):
            with self.assertRaises(ValueError): fn()

if __name__=='__main__': unittest.main()
