import hashlib
import secrets

from database import connect

SO_VONG_PBKDF2 = 100_000


def _bam_mat_khau(mat_khau, muoi=None):
    if muoi is None:
        muoi = secrets.token_bytes(16)
    bam = hashlib.pbkdf2_hmac(
        "sha256", mat_khau.encode("utf-8"), muoi, SO_VONG_PBKDF2
    )
    return f"pbkdf2${SO_VONG_PBKDF2}${muoi.hex()}${bam.hex()}"


def _kiem_tra_mat_khau(mat_khau, chuoi_bam):
    try:
        _, so_vong, muoi_hex, bam_hex = chuoi_bam.split("$")
        muoi = bytes.fromhex(muoi_hex)
        so_vong = int(so_vong)
    except (ValueError, TypeError):
        return False

    bam_moi = hashlib.pbkdf2_hmac(
        "sha256", mat_khau.encode("utf-8"), muoi, so_vong
    )
    return secrets.compare_digest(bam_moi.hex(), bam_hex)


def tao_tai_khoan(ten_dang_nhap, ho_ten, mat_khau, vai_tro):
    with connect() as db:
        ket_qua = db.execute("""
            INSERT INTO users (username, full_name, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (ten_dang_nhap, ho_ten, _bam_mat_khau(mat_khau), vai_tro))
    return ket_qua.lastrowid


def xac_thuc(ten_dang_nhap, mat_khau):
    with connect() as db:
        nguoi_dung = db.execute("""
            SELECT id, username, full_name, password_hash, role
            FROM users
            WHERE username = ?
        """, (ten_dang_nhap,)).fetchone()

    if nguoi_dung is None:
        return None
    if not _kiem_tra_mat_khau(mat_khau, nguoi_dung["password_hash"]):
        return None
    return nguoi_dung


def doc_tai_khoan():
    with connect() as db:
        return db.execute("""
            SELECT id, username, full_name, role, created_at
            FROM users
            ORDER BY id
        """).fetchall()


def doi_mat_khau(ma_tai_khoan, mat_khau_moi):
    with connect() as db:
        db.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE id = ?
        """, (_bam_mat_khau(mat_khau_moi), ma_tai_khoan))


def doi_vai_tro(ma_tai_khoan, vai_tro_moi):
    with connect() as db:
        db.execute("""
            UPDATE users
            SET role = ?
            WHERE id = ?
        """, (vai_tro_moi, ma_tai_khoan))


def xoa_tai_khoan(ma_tai_khoan):
    with connect() as db:
        db.execute("DELETE FROM users WHERE id = ?", (ma_tai_khoan,))


def seed_tai_khoan_mac_dinh():
    with connect() as db:
        da_co = db.execute("SELECT COUNT(*) AS so_luong FROM users").fetchone()
        if da_co["so_luong"] > 0:
            return

    cac_tai_khoan = [
        ("admin", "Quản trị viên", "admin123", "quan_tri"),
        ("nhanvien", "Nhân viên hỗ trợ", "nhanvien123", "nhan_vien"),
        ("khach", "Khách hàng", "khach123", "khach"),
    ]
    for ten, ho_ten, mat_khau, vai_tro in cac_tai_khoan:
        tao_tai_khoan(ten, ho_ten, mat_khau, vai_tro)
