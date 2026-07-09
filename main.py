import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Importujemy logikę backendową z lokalnego modułu
from backends import pobierz_dane_krypto, przygotuj_i_analizuj_dane


class KryptoApp:
    """
    Główna klasa aplikacji odpowiadająca za warstwę wizualną.
    Zarządza oknami Tkinter, elementami sterującymi oraz rysowaniem wykresów.
    """

    def __init__(self, root):
        self.root = root

        # Konfiguracja głównego okna aplikacji
        self.root.title("Panel Analizy Kryptowalut - Projekt Python")
        self.root.geometry("1100x700")

        # Ustawienie globalnego tła na ciemny motyw
        self.root.configure(bg="#1e1e1e")

        # Słownik służący połączeniem między interfejsem użytkownika a wymogami API CoinGecko
        self.kryptowaluty = {
            "Bitcoin (BTC)": "bitcoin",
            "Ethereum (ETH)": "ethereum",
            "Solana (SOL)": "solana",
            "Cardano (ADA)": "cardano",
            "Ripple (XRP)": "ripple"
        }

        # Wywołanie funkcji budującej wszystkie kontrolki wewnątrz okna
        self.stworz_interfejs()

    def stworz_interfejs(self):
        """
        Inicjalizuje i rozmieszcza wszystkie elementy GUI.
        """
        # STYLE
        # Używamy motywu 'clam', który pozwala na szerszą modyfikację kolorów niż domyślny motyw systemowy
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TLabel', background='#1e1e1e', foreground='#ffffff', font=('Arial', 10))
        style.configure('TFrame', background='#1e1e1e')
        style.configure('TRadiobutton', background='#1e1e1e', foreground='#ffffff')
        style.configure('TCheckbutton', background='#1e1e1e', foreground='#ffffff')

        # STRONA LEWA: PANEL STEROWANIA
        panel_lewy = ttk.Frame(self.root, padding=15)
        # pack() przypina panel do lewej krawędzi i rozciąga go na wysokość osi Y
        panel_lewy.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # Sekcja 1: Combobox - Lista rozwijana do wyboru waluty
        ttk.Label(panel_lewy, text="Wybierz kryptowalutę:", font=('Arial', 11, 'bold')).pack(anchor=tk.W, pady=(0, 5))
        self.combo_krypto = ttk.Combobox(panel_lewy, values=list(self.kryptowaluty.keys()), state="readonly", width=25)
        self.combo_krypto.current(0)  # Ustawia domyślny wybór na pierwszą pozycję (Bitcoin)
        self.combo_krypto.pack(anchor=tk.W, pady=(0, 20))

        # Sekcja 2: Wybór zakresu czasowego
        ttk.Label(panel_lewy, text="Zakres czasowy:", font=('Arial', 11, 'bold')).pack(anchor=tk.W, pady=(0, 5))
        self.wybrany_okres = tk.IntVar(value=30)  # Wartość domyślna to 30 dni

        ttk.Radiobutton(panel_lewy, text="Ostatnie 30 dni", variable=self.wybrany_okres, value=30,
                        style='TRadiobutton').pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(panel_lewy, text="Ostatnie 90 dni", variable=self.wybrany_okres, value=90,
                        style='TRadiobutton').pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(panel_lewy, text="Ostatni rok (365 dni)", variable=self.wybrany_okres, value=365,
                        style='TRadiobutton').pack(anchor=tk.W, pady=2)

        # Sekcja 3: Checkboxy - Opcje analityczne wykresu
        ttk.Label(panel_lewy, text="Opcje wykresu:", font=('Arial', 11, 'bold')).pack(anchor=tk.W, pady=(20, 5))
        self.pokaz_sma = tk.BooleanVar(value=False)
        ttk.Checkbutton(panel_lewy, text="Pokaż Trend (Średnia krocząca 7 dni)", variable=self.pokaz_sma,
                        style='TCheckbutton').pack(anchor=tk.W, pady=2)

        # Sekcja 4: Przycisk wyzwalający główne działanie programu
        self.btn_analizuj = tk.Button(panel_lewy, text="URUCHOM ANALIZĘ", bg="#00adb5", fg="white",
                                      font=('Arial', 11, 'bold'), command=self.wykonaj_analize, relief=tk.FLAT, padx=10,
                                      pady=5)
        self.btn_analizuj.pack(fill=tk.X, pady=30)

        # Sekcja 5: Pole tekstowe do prezentacji wyników
        ttk.Label(panel_lewy, text="Wyniki analizy statystycznej:", font=('Arial', 11, 'bold')).pack(anchor=tk.W,
                                                                                                     pady=(10, 5))
        # Ustawiamy state=tk.DISABLED, aby użytkownik nie mógł w nim pisać ręcznie
        self.txt_statystyki = tk.Text(panel_lewy, height=12, width=32, bg="#2d2d2d", fg="#eee", font=('Consolas', 10),
                                      state=tk.DISABLED)
        self.txt_statystyki.pack(anchor=tk.W)

        # STRONA PRAWA: OBSZAR WIZUALIZACJI
        self.panel_prawy = ttk.Frame(self.root)
        self.panel_prawy.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Utworzenie czystej figury Matplotlib
        self.figure, self.ax = plt.subplots(figsize=(6, 4), facecolor='#1e1e1e')

        # Zintegrowanie wykresu Matplotlib ze środowiskiem Tkinter
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.panel_prawy)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def wykonaj_analize(self):
        """
        Główny kontroler aplikacji. Pobiera dane wejściowe z interfejsu,
        przekazuje je do backendu, a wynik nanosi na interfejs.
        """
        # Pobranie wyborów użytkownika
        wybrana_nazwa = self.combo_krypto.get()
        coin_id = self.kryptowaluty[wybrana_nazwa]
        liczba_dni = self.wybrany_okres.get()

        # Zmiana kursora na tryb ładowania=
        self.root.config(cursor="watch")
        self.root.update()

        # POBRANIE DANYCH (Wywołanie funkcji z modułu backends.py)
        surowe_dane = pobierz_dane_krypto(coin_id, liczba_dni)

        # Zabezpieczenie przed brakiem danych
        if surowe_dane is None:
            messagebox.showerror("Błąd", "Nie udało się pobrać danych z API. Sprawdź połączenie internetowe.")
            self.root.config(cursor="")
            return

        # OBRÓBKA I OBLICZENIA (Wywołanie funkcji z modułu backends.py)
        df, staty = przygotuj_i_analizuj_dane(surowe_dane)

        if df is not None:
            # AKTUALIZACJA INTERFEJSU - WYNIKI TEKSTOWE
            self.txt_statystyki.config(state=tk.NORMAL)  # Odblokowanie pola tekstowego
            self.txt_statystyki.delete('1.0', tk.END)  # Wyczyszczenie starych wyników

            # Formatowanie tekstu wynikowego
            tekst_statystyk = (
                f"Analiza dla: {wybrana_nazwa}\n"
                f"Okres: {liczba_dni} dni\n"
                f"---------------------------\n"
                f"Max: {staty['cena_max']} USD\n"
                f"Data max: {staty['data_max']}\n\n"
                f"Min: {staty['cena_min']} USD\n"
                f"Data min: {staty['data_min']}\n\n"
                f"Średnia: {staty['cena_srednia']} USD\n"
                f"Średni wolumen: {staty['sredni_wolumen']:.0f} USD\n"
                f"Zwrot (ROI): {staty['roi_procent']}%\n"
                f"Ryzyko (Std): {staty['zmiennosc_ryzyko']}%\n"
            )
            self.txt_statystyki.insert(tk.END, tekst_statystyk)  # Wpisanie nowych danych
            self.txt_statystyki.config(state=tk.DISABLED)  # Ponowne zablokowanie pola

            # AKTUALIZACJA INTERFEJSU - WYKRESY
            self.ax.clear()
            self.ax.set_facecolor('#2d2d2d')

            # Rysowanie głównej osi czasu i cen
            self.ax.plot(df['Data'], df['Cena'], color='#00adb5', label='Cena USD', linewidth=2)

            # Złożoność wizualna: Jeśli użytkownik zaznaczył checkbox, dorysowujemy linię trendu (SMA)
            if self.pokaz_sma.get():
                self.ax.plot(df['Data'], df['SMA_7'], color='#ff2e63', linestyle='--', label='Trend (SMA 7 dni)',
                             linewidth=1.5)

            # Tytuł, siatka, legenda, kolory
            self.ax.set_title(f"Kurs {wybrana_nazwa} w czasie ostatnich {liczba_dni} dni", color='white', fontsize=12,
                              pad=15)
            self.ax.tick_params(colors='white', labelsize=9)
            self.ax.grid(True, color='#444444', linestyle=':')
            self.ax.legend(facecolor='#2d2d2d', edgecolor='none', labelcolor='white')

            # Zabezpieczenie przed nakładaniem się długich dat na osi X
            self.figure.autofmt_xdate()

            # Wymuszenie odświeżenia płótna Matplotlib
            self.canvas.draw()

        else:
            messagebox.showwarning("Ostrzeżenie", "Brak wystarczającej ilości danych do przeprowadzenia analizy.")

        # Przywrócenie domyślnego kursora po zakończeniu pracy
        self.root.config(cursor="")


# PUNKT WEJŚCIA APLIKACJI
if __name__ == "__main__":
    # Inicjalizacja silnika Tkinter
    root = tk.Tk()
    # Przekazanie głównego okna do klasy
    app = KryptoApp(root)
    # Rozpoczęcie pętli zdarzeń
    root.mainloop()