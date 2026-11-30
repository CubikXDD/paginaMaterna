import socket
from unittest import TestCase
from unittest.mock import call, patch
from scripts.iniciar import seleccionar_puerto


class SeleccionDePuertoTests(TestCase):
    def test_puerto_bloqueado_por_windows_usa_alternativa(self):
        with patch("scripts.iniciar.socket.socket") as factory:
            listener = factory.return_value.__enter__.return_value
            listener.bind.side_effect = [PermissionError(13, "Acceso al puerto denegado"), None]
            listener.getsockname.return_value = ("127.0.0.1", 8080)
            self.assertEqual(seleccionar_puerto(8000), 8080)
            self.assertEqual(listener.bind.call_args_list, [call(("127.0.0.1", 8000)), call(("127.0.0.1", 8080))])

    def test_puerto_ocupado_no_se_reutiliza(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as occupied:
            occupied.bind(("127.0.0.1", 0))
            occupied.listen()
            port = occupied.getsockname()[1]
            alternative = seleccionar_puerto(port)
            self.assertGreater(alternative, 0)
            self.assertNotEqual(alternative, port)

    def test_sin_puertos_disponibles_informa_el_problema(self):
        with patch("scripts.iniciar.socket.socket") as factory:
            listener = factory.return_value.__enter__.return_value
            listener.bind.side_effect = PermissionError(13, "Acceso denegado")
            with self.assertRaisesRegex(RuntimeError, "puerto local disponible"):
                seleccionar_puerto(8000)
