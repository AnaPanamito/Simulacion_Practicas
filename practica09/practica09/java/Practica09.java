import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Random;

/**
 * Práctica 09 - Simulación (UNL, Carrera de Computación)
 * Método de aceptación-rechazo de Von Neumann.
 *
 * Compilar: javac Practica09.java
 * Ejecutar: java Practica09        (alternativa JDK 11+: java Practica09.java)
 * Genera:   ../resultados/java_tabla_f2x.csv, java_tabla_f3x2.csv y java_aceptados_*.csv
 */
public class Practica09 {

    static final long SEMILLA = 42L;
    static final int[] TAMANOS = {1000, 5000, 10000};

    interface Fn { double ev(double x); }

    static double media(List<Double> v) {
        double s = 0;
        for (double d : v) s += d;
        return s / v.size();
    }

    static double varianza(List<Double> v) {
        double m = media(v), s = 0;
        for (double d : v) s += (d - m) * (d - m);
        return s / (v.size() - 1);
    }

    /** ALGORITMO ACEPTACION_RECHAZO con g(x)=1 (X uniforme en [0,1]). */
    static void simular(String nombre, Fn f, double M, double mediaTeo, double varTeo,
                        String archivoTabla, Random rnd) throws IOException {
        System.out.println("==============================================================");
        System.out.printf(Locale.US, "CASO %s  (M = %.1f, eficiencia teorica = %.2f %%)%n", nombre, M, 100 / M);
        System.out.println("==============================================================");
        System.out.printf("%-12s %-10s %-11s %-13s %-10s %-10s %-10s %-10s%n",
                "Candidatos", "Aceptados", "Rechazados", "Eficiencia(%)", "Media", "Media teo", "Var", "Var teo");

        try (PrintWriter pw = new PrintWriter(new FileWriter(archivoTabla))) {
            pw.println("candidatos,aceptados,rechazados,eficiencia_pct,eficiencia_teorica_pct,"
                    + "media_aceptados,media_teorica,varianza_aceptados,varianza_teorica");
            for (int N : TAMANOS) {
                int aceptados = 0, rechazados = 0;
                List<Double> xs = new ArrayList<>();
                for (int i = 0; i < N; i++) {
                    double X = rnd.nextDouble();          // X ~ g = U(0,1)
                    double U = rnd.nextDouble();          // U ~ U(0,1)
                    double R = f.ev(X) / (M * 1.0);       // R = f(X) / (M g(X)),  g(X) = 1
                    if (U <= R) {
                        xs.add(X);
                        aceptados++;
                    } else {
                        rechazados++;
                    }
                }
                double efic = aceptados * 100.0 / N;
                double m = media(xs), v = varianza(xs);
                System.out.printf(Locale.US, "%-12d %-10d %-11d %-13.2f %-10.4f %-10.4f %-10.4f %-10.4f%n",
                        N, aceptados, rechazados, efic, m, mediaTeo, v, varTeo);
                pw.printf(Locale.US, "%d,%d,%d,%.2f,%.2f,%.4f,%.4f,%.4f,%.4f%n",
                        N, aceptados, rechazados, efic, 100 / M, m, mediaTeo, v, varTeo);

                if (N == 10000) {   // guarda los aceptados de la corrida más grande para graficar
                    String f2 = archivoTabla.replace("java_tabla_", "java_aceptados_");
                    try (PrintWriter p2 = new PrintWriter(new FileWriter(f2))) {
                        p2.println("x_aceptado");
                        for (double d : xs) p2.printf(Locale.US, "%.6f%n", d);
                    }
                }
            }
        }
        System.out.println();
    }

    public static void main(String[] args) throws IOException {
        Random rnd = new Random(SEMILLA);
        // Parte principal: f(x) = 2x, M = 2, criterio U <= X
        simular("f(x)=2x", x -> 2 * x, 2.0, 2.0 / 3, 1.0 / 18,
                "../resultados/java_tabla_f2x.csv", rnd);
        // Actividad complementaria: f(x) = 3x^2, M = 3, criterio U <= X^2
        simular("f(x)=3x^2", x -> 3 * x * x, 3.0, 3.0 / 4, 3.0 / 80,
                "../resultados/java_tabla_f3x2.csv", rnd);
    }
}
