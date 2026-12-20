"""Boundaries and simulated allocation failures without allocating 2 GiB."""
import importlib.util
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch, MagicMock

import numpy as np
from i18n import LocalizedError, get_language, set_language
from signal1d import Signal1D
from plugins import _memory as mem
from plugins._wavelet import cwt, inversa, potencia
from plugins.visualiza_escalogram import Plugin as Scalogram


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_language, get_language())
        set_language('pt')
        self.source = Signal1D(valores=np.sin(2*np.pi*100*np.arange(1000)/1000))

    def test_hard_boundary(self):
        self.assertEqual(mem.MAX_CWT_BYTES, 2*1024**3)
        self.assertEqual(mem.check_matrix(1048576,128), mem.MAX_CWT_BYTES)
        self.assertLess(mem.check_matrix(1048575,128), mem.MAX_CWT_BYTES)
        with self.assertRaisesRegex(LocalizedError, '2 GiB'):
            mem.check_matrix(1048577,128)
        with patch.object(mem,'MAX_CWT_BYTES',100):
            with self.assertRaisesRegex(LocalizedError,'2 GiB'):
                cwt(self.source,30,200,64,1.5,1.)

    def test_preflight_bilingual(self):
        with patch.object(mem,'available_bytes',return_value=0), \
             patch('plugins._wavelet.np.empty', side_effect=AssertionError('allocation attempted')):
            with self.assertRaises(LocalizedError) as caught:
                cwt(self.source,30,200,64,1.5,1.)
            self.assertIn('Memória insuficiente', str(caught.exception))
            self.assertIn('Amostras: 1000; escalas: 64',str(caught.exception))
            set_language('en')
            self.assertIn('Insufficient memory',str(caught.exception))
            self.assertIn('Samples: 1000; scales: 64',str(caught.exception))

    def test_estimate_and_unknown(self):
        size = mem.matrix_bytes(1000,64)
        with patch.object(mem,'available_bytes',return_value=None):
            estimate = mem.check_workspace(1000,64,size)
        self.assertGreater(estimate,size)
        with patch.object(mem,'available_bytes',return_value=estimate):
            self.assertEqual(mem.check_workspace(1000,64,size),estimate)
        with patch.object(mem,'available_bytes',return_value=estimate-1):
            with self.assertRaises(LocalizedError):
                mem.check_workspace(1000,64,size)

    def test_cwt_allocation_failure(self):
        with patch.object(mem,'available_bytes',return_value=None), \
             patch('plugins._wavelet.np.fft.ifft',side_effect=MemoryError):
            with self.assertRaisesRegex(LocalizedError,'Não foi possível alocar'):
                cwt(self.source,30,200,64,1.5,1.)
        set_language('en')
        with patch.object(mem,'available_bytes',return_value=None), \
             patch('plugins._wavelet.np.fft.ifft',side_effect=MemoryError):
            with self.assertRaisesRegex(LocalizedError,'Could not allocate'):
                cwt(self.source,30,200,64,1.5,1.)

    def test_inverse_power_and_viewer_failures(self):
        with patch.object(mem,'available_bytes',return_value=None):
            w=cwt(self.source,30,200,64,1.5,1.)
        with patch.object(mem,'available_bytes',return_value=0):
            for operation in (lambda: inversa(w), lambda: potencia(w,0,0)):
                with self.assertRaisesRegex(LocalizedError,'Memória insuficiente'):
                    operation()
        with patch.object(mem,'available_bytes',return_value=None):
            with patch('plugins._wavelet.np.fft.fft',side_effect=MemoryError):
                with self.assertRaisesRegex(LocalizedError,'Não foi possível alocar'):
                    inversa(w)
            with patch('plugins._wavelet.np.abs',side_effect=MemoryError):
                with self.assertRaisesRegex(LocalizedError,'Não foi possível alocar'):
                    potencia(w,0,0)
        def failed_viewer(_):
            raise MemoryError
        with self.assertRaisesRegex(LocalizedError,'Não foi possível alocar'):
            Scalogram({}).funcao_executiva(w,viewer=failed_viewer)

    def test_numerical_regression(self):
        with patch.object(mem,'available_bytes',return_value=None):
            w=cwt(self.source,30,200,64,1.5,1.)
            self.assertEqual(w.valores.dtype,np.complex128)
            np.testing.assert_allclose(inversa(w).valores,self.source.valores,atol=1e-11)
            self.assertTrue(np.all(potencia(w,0,0).valores>=0))

    def test_graph_recovers_after_memory_refusal(self):
        from model import Graph
        graph = Graph()
        source, wavelet, viewer = [graph.add(kind,0,0) for kind in
                                  ('Gerador senoidal','Wavelet CWT','Visualiza escalograma')]
        graph.connect(source.id,wavelet.id,0)
        graph.connect(wavelet.id,viewer.id,0)
        output=[]
        # Plugin discovery reloads private modules, so patch the actual
        # memory helper used by this graph's CWT implementation.
        cwt_impl = wavelet._plugin.funcao_executiva.__func__.__globals__['cwt']
        budget_globals = cwt_impl.__wrapped__.__globals__['check_workspace'].__globals__
        with patch.dict(budget_globals, {'available_bytes': lambda: 0}):
            with self.assertRaises(LocalizedError):
                graph.execute(source.id,lambda result,mode: output.append(result))
        self.assertFalse(graph.buffers)
        self.assertFalse(output)
        with patch.dict(budget_globals, {'available_bytes': lambda: None}):
            graph.execute(source.id,lambda result,mode: output.append(result))
        self.assertEqual(len(output),1)
        self.assertEqual(output[0].valores.dtype,np.complex128)

    def test_windows_memory_query(self):
        def query(pointer):
            status=pointer._obj
            status.avail_phys=2000
            status.avail_page=1500
            status.avail_virtual=3000
            return 1
        fake=MagicMock()
        fake.kernel32.GlobalMemoryStatusEx.side_effect=query
        with patch.object(mem.ctypes,'windll',fake,create=True):
            self.assertEqual(mem._windows_available(),1500)

    def test_availability_fallback_and_mac(self):
        with patch.object(mem.sys,'platform','unknown'):
            self.assertIsNone(mem.available_bytes())
        with patch.object(mem,'_linux_available',side_effect=OSError), patch.object(mem.sys,'platform','linux'):
            self.assertIsNone(mem.available_bytes())
        with patch.object(mem.subprocess,'check_output',return_value=(
                'Mach Virtual Memory Statistics: (page size of 16384 bytes)\n'
                'Pages free: 3.\nPages inactive: 5.\nPages speculative: 2.\n')):
            self.assertEqual(mem._mac_available(),10*16384)


@unittest.skipUnless(importlib.util.find_spec('h5py'), 'h5py not installed')
class HDFMemoryTests(unittest.TestCase):
    def test_shared_cap_preflight_and_atomic_save(self):
        from plugins._hdf5 import save_signal, load_signal
        hdf_globals = save_signal.__wrapped__.__globals__
        budget_globals = hdf_globals['check_workspace'].__globals__
        with patch.dict(budget_globals, {'available_bytes': lambda: None}), \
             patch.object(mem,'available_bytes',return_value=None):
            w=cwt(Signal1D(valores=np.arange(1000)),30,200,64,1.5,1.)
            with tempfile.TemporaryDirectory() as temp:
                path=Path(temp)/'wavelet.h5'
                save_signal(path,w)
                np.testing.assert_array_equal(load_signal(path).valores,w.valores)
                original=path.read_bytes()
                with patch.dict(budget_globals, {'MAX_CWT_BYTES': w.valores.nbytes-1}):
                    for operation in (lambda: save_signal(path,w), lambda: load_signal(path)):
                        with self.assertRaisesRegex(LocalizedError,'2 GiB'):
                            operation()
                with patch.dict(budget_globals, {'available_bytes': lambda: 0}):
                    for operation in (lambda: save_signal(path,w), lambda: load_signal(path)):
                        with self.assertRaisesRegex(LocalizedError,'Memória insuficiente'):
                            operation()
                with patch.dict(hdf_globals, {'_write_2d': MagicMock(side_effect=MemoryError)}):
                    with self.assertRaises(LocalizedError):
                        save_signal(path,w)
                with patch.dict(hdf_globals, {'_read_2d': MagicMock(side_effect=MemoryError)}):
                    with self.assertRaises(LocalizedError):
                        load_signal(path)
                self.assertEqual(path.read_bytes(),original)
                self.assertEqual(list(Path(temp).iterdir()),[path])


if __name__ == '__main__':
    unittest.main()
