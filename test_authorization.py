import tempfile
import unittest
from pathlib import Path
from ring_core.authorization import AuthorizationStore, ROLE_PERMISSIONS

class TestAuthorization(unittest.TestCase):
    def test_default_is_participant_and_roles_are_least_privilege(self):
        with tempfile.TemporaryDirectory() as td:
            a = AuthorizationStore(Path(td) / 'auth.json')
            self.assertEqual(a.role_for('P-1'), 'participant')
            self.assertTrue(a.allowed('P-1', 'memory.write', 'room', 'r1'))
            self.assertFalse(a.allowed('P-1', 'project.manage', 'room', 'r1'))
            a.bootstrap_founder('F-1')
            a.assign('F-1', 'O-1', 'observer')
            self.assertTrue(a.allowed('O-1', 'message.read'))
            self.assertFalse(a.allowed('O-1', 'message.write'))
            self.assertFalse(a.allowed('A-1', 'governance.manage'))

    def test_founder_bootstrap_assign_revoke_and_persistence(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'auth.json'
            a = AuthorizationStore(path)
            a.bootstrap_founder('FOUNDER-1')
            self.assertEqual(a.role_for('FOUNDER-1'), 'founder')
            g = a.assign('FOUNDER-1', 'PM-1', 'project_manager', 'room', 'alpha')
            self.assertTrue(a.allowed('PM-1', 'project.manage', 'room', 'alpha'))
            self.assertFalse(a.allowed('PM-1', 'project.manage', 'room', 'beta'))
            self.assertIsNone(a.revoke('FOUNDER-1', 'missing'))
            a.revoke('FOUNDER-1', g['grant_id'])
            self.assertFalse(a.allowed('PM-1', 'project.manage', 'room', 'alpha'))
            b = AuthorizationStore(path)
            self.assertEqual(b.role_for('FOUNDER-1'), 'founder')
            self.assertTrue(any(x['action'] == 'role_revoked' for x in b.audit))

    def test_admin_cannot_assign_reserved_roles(self):
        with tempfile.TemporaryDirectory() as td:
            a = AuthorizationStore(Path(td) / 'auth.json')
            a.bootstrap_founder('F')
            with self.assertRaises(PermissionError):
                a.assign('SYS-ADMIN', 'X', 'institutional_steward')
            with self.assertRaises(PermissionError):
                a.assign('F', 'X', 'founder')
            with self.assertRaises(PermissionError):
                a.assign('F', 'F', 'observer')
            founder_grant = next(g for g in a.grants if g['role'] == 'founder')
            with self.assertRaises(PermissionError):
                a.revoke('F', founder_grant['grant_id'])

if __name__ == '__main__': unittest.main()
