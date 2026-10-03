import unittest
import sys
from datetime import date, timedelta

if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from app import app, obtener_conexion, ADMIN_USER, ADMIN_PASS

class TestPeluqueriaWeb(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_01_landing_page(self):
        """1. Pantalla inicial (Home/Landing)"""
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn('La Peluquería Unisex', html)
        self.assertIn('Tu belleza, nuestro momento.', html)
        self.assertIn('Reserva de turno', html)
        self.assertIn('/turnos', html)
        print("[OK] Test 01 - Landing Page: 200 OK y contenido verificado.")

    def test_02_turnos_wizard_elements(self):
        """2. Asistente de reservas (/turnos): 4 peluqueras, Betiana sin foto, 3 servicios, horarios"""
        resp = self.client.get('/turnos')
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)

        # 4 peluqueras
        self.assertIn('Maria Sol Rodriguez', html)
        self.assertIn('Betiana Villada', html)
        self.assertIn('Lorena Angulo', html)
        self.assertIn('Kris Sotomayor', html)

        # Regla estricta: Betiana Villada NO debe tener fotografía
        self.assertNotIn('peluquera2.jpeg', html)
        self.assertNotIn('peluquera2.jpg', html)
        self.assertIn('avatar-placeholder-empty', html)

        # Servicios con precios
        self.assertIn('Tintura', html)
        self.assertIn('$20.000', html)
        self.assertIn('Corte', html)
        self.assertIn('$12.000', html)
        self.assertIn('Corte con barba', html)
        self.assertIn('$15.000', html)

        # Elementos del calendario y horarios
        self.assertIn('calendarDaysGrid', html)
        self.assertIn('gridHorarios', html)
        print("[OK] Test 02 - Wizard /turnos: 200 OK, 4 peluqueras (Betiana sin foto), 3 servicios, precios correctos.")

    def test_03_occupied_slots_api(self):
        """3. API /api/turnos/ocupados per-peluquera"""
        hoy = date.today()
        dias_hasta_martes = (1 - hoy.weekday()) % 7
        if dias_hasta_martes == 0:
            dias_hasta_martes = 7
        proximo_martes = (hoy + timedelta(days=dias_hasta_martes)).strftime('%Y-%m-%d')

        # Maria Sol Rodriguez (ID 1) tiene el turno semilla de las 10:00 hs
        resp1 = self.client.get(f'/api/turnos/ocupados?peluquera_id=1&fecha={proximo_martes}')
        self.assertEqual(resp1.status_code, 200)
        data1 = resp1.get_json()
        self.assertIn('10:00', data1.get('horarios_ocupados', []))

        # Betiana Villada (ID 2) NO tiene ocupado ese horario
        resp2 = self.client.get(f'/api/turnos/ocupados?peluquera_id=2&fecha={proximo_martes}')
        self.assertEqual(resp2.status_code, 200)
        data2 = resp2.get_json()
        self.assertNotIn('10:00', data2.get('horarios_ocupados', []))
        print("[OK] Test 03 - API Horarios Ocupados: Ocupacion por profesional verificada.")

    def test_04_booking_confirmation_and_conflict_prevention(self):
        """4. Confirmación de turno y prevención de colisión (doble reserva)"""
        hoy = date.today()
        dias_hasta_martes = (1 - hoy.weekday()) % 7
        if dias_hasta_martes == 0:
            dias_hasta_martes = 7
        proximo_martes = (hoy + timedelta(days=dias_hasta_martes)).strftime('%Y-%m-%d')

        # Intento de reservar turno ya ocupado (Sol Rodriguez, próximo martes a las 10:00)
        resp_conflict = self.client.post('/api/turnos/confirmar', json={
            'peluquera_id': 1,
            'servicio_id': 1,
            'fecha': proximo_martes,
            'hora': '10:00'
        })
        self.assertEqual(resp_conflict.status_code, 409)
        self.assertIn('error', resp_conflict.get_json())

        # Reserva legítima para Betiana Villada (ID 2, próximo martes a las 15:30)
        with obtener_conexion() as con:
            con.execute("DELETE FROM turnos WHERE peluquera_id = 2 AND fecha = ? AND hora = '15:30'", (proximo_martes,))

        resp_ok = self.client.post('/api/turnos/confirmar', json={
            'peluquera_id': 2,
            'servicio_id': 2,
            'fecha': proximo_martes,
            'hora': '15:30'
        })
        self.assertEqual(resp_ok.status_code, 200)
        data_ok = resp_ok.get_json()
        self.assertTrue(data_ok.get('exito') or data_ok.get('success'))

        # Verificamos que ahora 15:30 aparece en ocupados para Betiana
        resp_check = self.client.get(f'/api/turnos/ocupados?peluquera_id=2&fecha={proximo_martes}')
        self.assertIn('15:30', resp_check.get_json().get('horarios_ocupados', []))
        print("[OK] Test 04 - API Confirmar Turno: Persistencia SQLite y prevencion de colision OK.")

    def test_05_admin_login_and_panel_metrics(self):
        """5. Autenticación y Panel de Administración con métricas y contador dinámico"""
        # Acceso no autenticado redirige a login
        resp_unauth = self.client.get('/admin')
        self.assertEqual(resp_unauth.status_code, 302)
        self.assertIn('/admin/login', resp_unauth.headers['Location'])

        # Intento de login inválido
        resp_bad = self.client.post('/admin/login', data={'usuario': 'admin', 'password': 'incorrecta'}, follow_redirects=True)
        self.assertIn('Credenciales incorrectas', resp_bad.get_data(as_text=True))

        # Login correcto con credenciales requeridas (peluunisex / lapelu123)
        resp_login = self.client.post('/admin/login', data={'usuario': ADMIN_USER, 'password': ADMIN_PASS}, follow_redirects=True)
        self.assertEqual(resp_login.status_code, 200)
        html_panel = resp_login.get_data(as_text=True)
        self.assertIn('Panel Administrativo de Gestión', html_panel)
        self.assertIn('Recaudación Total', html_panel)
        self.assertIn('Filtrar por Peluquera', html_panel)
        print("[OK] Test 05 - Panel Admin: Autenticacion, metricas de recaudacion y filtros OK.")

    def test_06_admin_edit_and_delete_turno(self):
        """6. Edición y Eliminación de turnos (con liberación de horario y actualización de dinero)"""
        with self.client.session_transaction() as sess:
            sess['admin_autenticado'] = True
            sess['admin_usuario'] = ADMIN_USER

        hoy = date.today()
        dias_hasta_martes = (1 - hoy.weekday()) % 7
        if dias_hasta_martes == 0:
            dias_hasta_martes = 7
        proximo_martes = (hoy + timedelta(days=dias_hasta_martes)).strftime('%Y-%m-%d')

        # Insertamos un turno de prueba para editar y eliminar
        with obtener_conexion() as con:
            con.execute("DELETE FROM turnos WHERE fecha = ? AND hora = '18:00'", (proximo_martes,))
            cur = con.execute(
                "INSERT INTO turnos (peluquera_id, servicio_id, precio, fecha, hora, nombre_cliente) VALUES (3, 2, 12000, ?, '18:00', 'Test Admin')",
                (proximo_martes,)
            )
            turno_id = cur.lastrowid

        # Editar turno a las 18:30 con servicio 3 ($15.000)
        resp_edit = self.client.post('/admin/turnos/editar', data={
            'turno_id': turno_id,
            'peluquera_id': 3,
            'servicio_id': 3,
            'fecha': proximo_martes,
            'hora': '18:30'
        }, follow_redirects=True)
        self.assertEqual(resp_edit.status_code, 200)

        # Verificar en DB el cambio
        with obtener_conexion() as con:
            t = con.execute("SELECT hora, precio FROM turnos WHERE id = ?", (turno_id,)).fetchone()
            self.assertEqual(t['hora'], '18:30')
            self.assertEqual(t['precio'], 15000)

        # Eliminar el turno
        resp_del = self.client.post('/admin/turnos/eliminar', data={'turno_id': turno_id}, follow_redirects=True)
        self.assertEqual(resp_del.status_code, 200)

        # Verificar que ya no existe y el horario quedó libre
        with obtener_conexion() as con:
            existe = con.execute("SELECT id FROM turnos WHERE id = ?", (turno_id,)).fetchone()
            self.assertIsNone(existe)

        print("[OK] Test 06 - Admin Edicion y Eliminacion: Modificacion de turno, liberacion de slot y balance OK.")

if __name__ == '__main__':
    unittest.main()
