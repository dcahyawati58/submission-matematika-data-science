import math, random, string
import numpy as np
import pandas as pd

import scipy.stats as stats
from dataclasses import dataclass

# ============================================================
# Tugas 1: Menghitung Proporsi Sampel yang Dibutuhkan
# ============================================================

def estimate_sample_size_proportions(p1, p2, alpha=0.05, beta=0.20, two_sided=True):
    """
    Menghitung jumlah sampel minimum yang dibutuhkan untuk mengetahui perbedaan dua proporsi (Uji dua proporsi).

    Params:
    - p1 (float): Proporsi keberhasilan pada kelompok origin.
    - p2 (float): Proporsi keberhasilan pada kelompok varian.
    - alpha (float): Tingkat Signifikansi (default 0.05).
    - beta (float): Probabilitas kesalahan tipe II (default 0.20, artinya power 80%).
    - two_sided (bool): Jika True, gunakan uji dua sisi.

    Return:
    - n (int): Jumlah sampel minimum per kelompok.
    """

    ## JANGAN UBAH KODE BAGIAN INI ##
    k = 1  # Mengasumsikan kelompok sama besar.

    # Menghitung peluang kegagalan dari masing-masing kelompok
    q1 = (1 - p1)
    q2 = (1 - p2)

    # Rata-rata dari dua proporsi
    p_bar = (p1 + k * p2) / (1 + k)
    q_bar = 1 - p_bar

    # Selisih absolut antara dua proporsi
    delta = abs(p2 - p1)

    # Jika uji dua sisi, sesuaikan nilai alpha
    if two_sided:
          alpha = alpha / 2
    ## HINGGA BAGIAN KODE INI

    # Mendefinisikan z-score dari distribusi normal untuk alpha dan beta.
    z_alpha = stats.norm.ppf(1 - (alpha)) # z1-alpha/2
    z_beta = stats.norm.ppf(1 - (beta))   # z1-beta

    # MULAI KODE DI SINI
    numerator = (math.sqrt(p_bar * q_bar * (1 + 1/k)) * z_alpha + math.sqrt(p1 * q1 + (p2 * q2) / k) * z_beta) ** 2
    n = numerator / (delta ** 2)
    # AKHIRI KODE DI SINI

    return math.ceil(n)


# Pengujian
sample_size_needed = estimate_sample_size_proportions(0.69, 0.72)
print(sample_size_needed)
# Output yang diharapkan: 3627

active_users_per_day = 997

# MULAI KODE DI SINI
n_days = math.ceil((2 * sample_size_needed) / active_users_per_day)
# AKHIRI KODE DI SINI

print(f"AB tes harus dijalankan selama {n_days} hari untuk mendapatkan data yang cukup.")


# ============================================================
# Tugas 2: Membuat Data Pengguna
# ============================================================

# JANGAN MENGUBAH FUNGSI INI #
def create_unique_user_ids(num_users):
    """
    Menghasilkan sejumlah ID pengguna acak yang terdiri dari kombinasi huruf kapital ASCII dan angka
    dengan panjang tetap sebanyak 10 karakter.

    Parameter:
    - num_users (int): Jumlah ID unik yang ingin dihasilkan.

    Return:
    - user_ids (List[str]): List berisi ID unik hasil generate.
    """
    user_ids = []

    while len(user_ids) < num_users:
        new_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        if new_id not in user_ids:
            user_ids.append(new_id)

    return list(user_ids)


def generate_df_ab_test(n_days):

    ## JANGAN UBAH BAGIAN KODE DARI SINI
    np.random.seed(69)

    daily_users = 499
    n_origin = int(daily_users*n_days*np.random.uniform(0.98, 1.02))
    n_varian = int(daily_users*n_days*np.random.uniform(0.98, 1.02))

    data_origin = np.random.choice([0, 1], size=n_origin, p=[1-0.69, 0.69])
    data_varian = np.random.choice([0, 1], size=n_varian, p=[1-0.73, 0.73])
    ## HINGGA BAGIAN KODE INI

    ## MULAI KODE DI SINI
    user_ids = create_unique_user_ids(n_origin + n_varian)

    origin_dict = {
        "user_id": user_ids[:n_origin],
        "user_type": "origin",
        "converted": data_origin
    }
    varian_dict = {
        "user_id": user_ids[n_origin:],
        "user_type": "varian",
        "converted": data_varian
    }

    origin_df = pd.DataFrame(origin_dict)
    varian_df = pd.DataFrame(varian_dict)
    ## AKHIRI KODE DI SINI

    df_ab_test = pd.concat([origin_df, varian_df]).sample(frac=1).reset_index(drop=True)

    return df_ab_test


# Pengujian
df = generate_df_ab_test(n_days)

origin_data = df[df["user_type"]=="origin"]["converted"]
varian_data = df[df["user_type"]=="varian"]["converted"]

print(f"{len(origin_data)} pengguna melihat website asli dengan tingkat rasio konversi (converstion_rate) adalah {origin_data.mean():.4f}")
print(f"{len(varian_data)} pengguna melihat website dengan fitur baru memiliki tingkat rasio konversi (converstion_rate) adalah {varian_data.mean():.4f}")


# ============================================================
# dataclass metrics_estimation
# ============================================================

@dataclass
class metrics_estimation:
    n: int
    x: int
    p: float

    def __repr__(self):
        return f"sample_params(n={self.n}, x={self.x}, p={self.p:.3f})"


# ============================================================
# Tugas 3: Menghitung Metrik untuk Z-Test
# ============================================================

def generate_proportion_metrics(data):
    """
    Menghitung metrik relevan dari sampel untuk data, seperti proporsi.

    Parameters:
    - data (pandas.core.series.Series): Data Sampel.

    Returns:
    - metrics_estimation: Metrik yang disimpan sebagai objek class `estimation_metrics`.
    """

    ## MULAI KODE DI SINI
    metrics = metrics_estimation(
        n=len(data),
        x=int(data.sum()),
        p=data.mean()
    )
    ## AKHIRI KODE DI SINI

    return metrics


# Pengujian
origin_metrics = generate_proportion_metrics(origin_data)
print(f"Kelompok origin: n={origin_metrics.n}, x={origin_metrics.x}, dan p={origin_metrics.p:.4f}\n")

varian_metrics = generate_proportion_metrics(varian_data)
print(f"Kelompok varian: n={varian_metrics.n}, x={varian_metrics.x}, dan p={varian_metrics.p:.4f}")


# ============================================================
# Tugas 4: Menghitung Z-Test (Bagian: Proporsi Gabungan)
# ============================================================

def compute_pooled_proportion(origin_metrics, varian_metrics):
    """
    Menghitung proporsi gabungan dari dua sampel untuk analisis perbandingan proporsi.

    Parameters:
    - origin_metrics (metrics_estimation): Objek yang berisi metrik untuk z-test dari kelompok origin.
    - varian_metrics (metrics_estimation): Objek yang berisi metrik untuk z-test dari kelompok varian.

    Returns:
    - pooled_proportions (numpy.float): Proporsi Gabungan.
    """

    ## MULAI KODE DI SINI
    x1 = origin_metrics.x
    n1 = origin_metrics.n
    x2 = varian_metrics.x
    n2 = varian_metrics.n

    pooled_proportions = (x1 + x2) / (n1 + n2)
    ## AKHIRI KODE DI SINI

    return pooled_proportions


# Pengujian
pp = compute_pooled_proportion(origin_metrics, varian_metrics)
print(f"Proporsi gabungan untuk data sampel AB Test: {pp:.4f}")


# ============================================================
# Tugas 5: Menghitung Z-Test (Bagian: Rumus Utama)
# ============================================================

def z_statistic_diff_proportions(origin_metrics, varian_metrics):
    """
    Menghitung z-statistic untuk perbedaan kedua proporsi.

    Parameters:
    - origin_metrics (metrics_estimation): Metrik untuk sampel kelompok origin.
    - varian_metrics (metrics_estimation): Metrik untuk sampel kelompok varian.

    Returns:
    - z (numpy.float): Nilai z-statistic
    """

    ## MULAI KODE DI SINI
    p_hat = compute_pooled_proportion(origin_metrics, varian_metrics)

    p1 = origin_metrics.p
    p2 = varian_metrics.p
    n1 = origin_metrics.n
    n2 = varian_metrics.n

    z = (p1 - p2) / np.sqrt(p_hat * (1 - p_hat) * (1/n1 + 1/n2))
    ## AKHIRI KODE DI SINI

    return z


# Pengujian
z = z_statistic_diff_proportions(origin_metrics, varian_metrics)
print(f"Nilai z statistic untuk AB test adalah {z:.4f}")


# ============================================================
# Tugas 6: Menolak/Menerima Hipotesis
# ============================================================

def reject_nh_z_statistic(z_statistic, alpha=0.05):
    """
    Menentukan diterima atau ditolaknya hipotesis nol dalam z-test.

    Parameters:
    - z_statistics (float): Nilai z-statistik dari dua proporsi.
    - alpha (float, opsional): Tingkat signifikansi yang digunakan. Nilai default adalah 0.05

    Returns:
    - reject (bool): Bernilai True jika hipotesis nol harus ditolak dan False jika tidak ditolak.
    """

    reject = False

    ## MULAI KODE DI SINI
    p_value = 2 * (1 - stats.norm.cdf(abs(z_statistic)))

    if p_value < alpha:
        reject = True
    ## AKHIRI KODE DI SINI

    return reject


# Pengujian
alpha = 0.05
tolak_nh = reject_nh_z_statistic(z, alpha)

print(f"Hipotesis nol {'' if tolak_nh else 'tidak '}dapat ditolak pada tingkat signifikansi {alpha:.2f}.\n")

pesan = "" if tolak_nh else "Tidak "
print(f"{pesan}Ada cukup bukti statistik untuk menolak H0.\n"
      f"Dengan kata lain, dapat disimpulkan bahwa ada perbedaan yang {pesan}signifikan secara statistik antara kedua proporsi.")
