def hitung_nilai_akhir(kehadiran: float, tugas: float, uts: float, uas: float) -> float:
    for label, nilai in (
        ("Kehadiran", kehadiran),
        ("Tugas", tugas),
        ("UTS", uts),
        ("UAS", uas),
    ):
        if not (0 <= nilai <= 100):
            raise ValueError(f"{label} harus berada di rentang 0-100.")
    return round(0.1 * kehadiran + 0.2 * tugas + 0.3 * uts + 0.4 * uas, 2)


def konversi_nilai_huruf(nilai_akhir: float) -> tuple[str, int]:
    if nilai_akhir >= 85:
        return "A", 4
    if nilai_akhir >= 70:
        return "B", 3
    if nilai_akhir >= 55:
        return "C", 2
    if nilai_akhir >= 40:
        return "D", 1
    return "E", 0