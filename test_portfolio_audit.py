import unittest
from portfolio_audit import audit, GitHubError


def repo(name, **kwargs):
    return dict(full_name=f'user/{name}', html_url=f'https://github.com/user/{name}', **kwargs)


class AuditTests(unittest.TestCase):
    def test_metadata_and_sort(self):
        rows = audit('user', lambda _: [repo('z', topics=['ai'], description='Demo', license={'spdx_id': 'MIT'}), repo('a')])
        self.assertEqual([r['name'] for r in rows], ['user/a', 'user/z'])
        self.assertFalse(rows[0]['description'])
        self.assertIsNone(rows[0]['license'])
        self.assertEqual(rows[1]['topics'], 1)
        self.assertEqual(rows[1]['license'], 'MIT')

    def test_pagination(self):
        calls = []
        def fetch(path):
            calls.append(path)
            return [repo(str(i)) for i in range(100)] if len(calls) == 1 else [repo('last')]
        self.assertEqual(len(audit('user', fetch)), 101)
        self.assertIn('page=2', calls[1])

    def test_private_exclusion(self):
        self.assertEqual(audit('user', lambda _: [repo('private', private=True)]), [])

    def test_invalid_user(self):
        with self.assertRaises(ValueError):
            audit('../user', lambda _: self.fail('unexpected API call'))

    def test_error_is_not_empty_report(self):
        def fetch(_):
            raise GitHubError('rate limit')
        with self.assertRaises(GitHubError):
            audit('user', fetch)


if __name__ == '__main__':
    unittest.main()
