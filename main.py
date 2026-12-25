import csv
import time
import matplotlib.pyplot as plt

DATASET = "household_energy_consumption.csv"
HASIL_CSV = "benchmark_results.csv"
HASIL_GRAFIK = "benchmark_graph.png"


# Membaca dataset CSV
def baca_dataset():
    data = []

    with open(DATASET, "r", encoding="utf-8-sig") as file:
        pembaca = csv.DictReader(file)

        for baris in pembaca:
            baris["Energy_Consumption_kWh"] = float(
                baris["Energy_Consumption_kWh"]
            )
            data.append(baris)

    return data


# Membandingkan dua record berdasarkan energi, lalu tanggal
def lebih_kecil(data1, data2):
    energi1 = data1["Energy_Consumption_kWh"]
    energi2 = data2["Energy_Consumption_kWh"]

    if energi1 < energi2:
        return True
    elif energi1 > energi2:
        return False
    else:
        return data1["Date"] <= data2["Date"]


# Menggabungkan dua bagian data yang sudah terurut
def gabung(data, kiri, tengah, kanan):
    hasil = []
    i = kiri
    j = tengah

    while i < tengah and j < kanan:
        if lebih_kecil(data[i], data[j]):
            hasil.append(data[i])
            i += 1
        else:
            hasil.append(data[j])
            j += 1

    while i < tengah:
        hasil.append(data[i])
        i += 1

    while j < kanan:
        hasil.append(data[j])
        j += 1

    for k in range(len(hasil)):
        data[kiri + k] = hasil[k]


# Iterative Merge Sort: Bottom-Up, menggunakan perulangan
def iterative_merge_sort(data):
    n = len(data)
    ukuran = 1

    while ukuran < n:
        kiri = 0

        while kiri < n:
            tengah = min(kiri + ukuran, n)
            kanan = min(kiri + 2 * ukuran, n)

            if tengah < kanan:
                gabung(data, kiri, tengah, kanan)

            kiri += 2 * ukuran

        ukuran *= 2

    return data


# Recursive Merge Sort: Top-Down, menggunakan rekursi
def recursive_merge_sort(data):
    if len(data) <= 1:
        return data

    tengah = len(data) // 2
    bagian_kiri = recursive_merge_sort(data[:tengah])
    bagian_kanan = recursive_merge_sort(data[tengah:])

    return gabung_recursive(bagian_kiri, bagian_kanan)


# Menggabungkan dua list pada versi rekursif
def gabung_recursive(kiri, kanan):
    hasil = []
    i = 0
    j = 0

    while i < len(kiri) and j < len(kanan):
        if lebih_kecil(kiri[i], kanan[j]):
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1

    while i < len(kiri):
        hasil.append(kiri[i])
        i += 1

    while j < len(kanan):
        hasil.append(kanan[j])
        j += 1

    return hasil


# Menampilkan 10 record pertama setelah diurutkan
def tampilkan_hasil(data):
    print("\n10 data pertama setelah diurutkan:")
    print("Household_ID | Date       | Energy (kWh)")

    for baris in data[:10]:
        print(
            baris["Household_ID"], "|",
            baris["Date"], "|",
            baris["Energy_Consumption_kWh"]
        )


# Mengukur rata-rata running time dari 5 percobaan
def ukur_waktu(data, jenis):
    total_waktu = 0

    for i in range(5):
        data_uji = data.copy()

        mulai = time.perf_counter()

        if jenis == "iterative":
            iterative_merge_sort(data_uji)
        else:
            recursive_merge_sort(data_uji)

        selesai = time.perf_counter()
        total_waktu += selesai - mulai

    return (total_waktu / 5) * 1000


# Membandingkan running time untuk beberapa input size
def benchmark(data):
    ukuran_data = [10, 100, 500, 1000, 5000, 10000, 50000, len(data)]
    ukuran_data = sorted(set(n for n in ukuran_data if n <= len(data)))

    hasil = []

    print("\nTABEL PERBANDINGAN RUNNING TIME")
    print("Input Size | Iterative (ms) | Recursive (ms)")

    for n in ukuran_data:
        data_uji = data[:n]

        waktu_iterative = ukur_waktu(data_uji, "iterative")
        waktu_recursive = ukur_waktu(data_uji, "recursive")

        print(
            n, "|",
            round(waktu_iterative, 6), "|",
            round(waktu_recursive, 6)
        )

        hasil.append({
            "Input_Size": n,
            "Iterative_Time_ms": waktu_iterative,
            "Recursive_Time_ms": waktu_recursive
        })

    return hasil


# Menyimpan tabel benchmark ke CSV
def simpan_csv(hasil):
    with open(HASIL_CSV, "w", newline="", encoding="utf-8") as file:
        kolom = [
            "Input_Size",
            "Iterative_Time_ms",
            "Recursive_Time_ms"
        ]

        penulis = csv.DictWriter(file, fieldnames=kolom)
        penulis.writeheader()
        penulis.writerows(hasil)

    print("\nHasil benchmark disimpan ke", HASIL_CSV)


# Membuat grafik dari hasil benchmark
def buat_grafik(hasil):
    ukuran = [baris["Input_Size"] for baris in hasil]
    iterative = [baris["Iterative_Time_ms"] for baris in hasil]
    recursive = [baris["Recursive_Time_ms"] for baris in hasil]

    plt.plot(ukuran, iterative, marker="o", label="Iterative Merge Sort")
    plt.plot(ukuran, recursive, marker="s", label="Recursive Merge Sort")

    plt.xlabel("Input Size (n)")
    plt.ylabel("Running Time (ms)")
    plt.title("Perbandingan Running Time Merge Sort")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(HASIL_GRAFIK, dpi=200)
    plt.show()

    print("Grafik disimpan ke", HASIL_GRAFIK)


# Menu utama aplikasi
def main():
    print("========================================")
    print("       APLIKASI ANALISIS MERGE SORT")
    print("       KELOMPOK 21")
    print("========================================")

    try:
        data = baca_dataset()
    except FileNotFoundError:
        print("Dataset tidak ditemukan. Pastikan file CSV satu folder dengan main.py.")
        return

    print("Dataset berhasil dibaca:", len(data), "record")

    while True:
        print("\nMENU UTAMA")
        print("1. Iterative Merge Sort")
        print("2. Recursive Merge Sort")
        print("3. Benchmark dan grafik")
        print("0. Keluar")

        pilihan = input("Pilih menu: ")

        if pilihan == "1" or pilihan == "2":
            try:
                n = int(input("Masukkan jumlah data: "))
                if n < 1 or n > len(data):
                    print("Jumlah data tidak sesuai.")
                    continue
            except ValueError:
                print("Input harus berupa angka.")
                continue

            data_uji = data[:n]
            mulai = time.perf_counter()

            if pilihan == "1":
                hasil_urut = iterative_merge_sort(data_uji)
                nama = "Iterative Merge Sort"
            else:
                hasil_urut = recursive_merge_sort(data_uji)
                nama = "Recursive Merge Sort"

            selesai = time.perf_counter()
            waktu = (selesai - mulai) * 1000

            print("\nAlgoritma:", nama)
            print("Jumlah data:", n)
            print("Running time:", round(waktu, 6), "ms")
            tampilkan_hasil(hasil_urut)

        elif pilihan == "3":
            hasil = benchmark(data)
            simpan_csv(hasil)
            buat_grafik(hasil)

        elif pilihan == "0":
            print("Program selesai.")
            break

        else:
            print("Pilihan tidak tersedia.")


if __name__ == "__main__":
    main()
