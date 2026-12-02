#include "henon_solver.h"

void run_henon_simulation(int num_iterations, double a, double b, double x0, double y0, const char *filepath) {
    FILE *f = fopen(filepath, "wb");
    if (!f) {
        perror("Erreur d'ouverture du fichier de sortie");
        return;
    }

    double x = x0;
    double y = y0;

    // 1. ÉTAPE DE CHAUFFE (Burn-in) : 1000 itérations sans écrire
    for (int i = 0; i < 1000; i++) {
        double x_next = 1.0 - a * x * x + y;
        double y_next = b * x;
        x = x_next;
        y = y_next;

        if (x > 10.0 || x < -10.0 || y > 10.0 || y < -10.0) {
            fclose(f);
            return; 
        }
    }

    // 2. BOUCLE D'ACQUISITION
    for (int i = 0; i < num_iterations; i++) {
        double x_next = 1.0 - a * x * x + y;
        double y_next = b * x;
        
        x = x_next;
        y = y_next;

        if (x > 10.0 || x < -10.0 || y > 10.0 || y < -10.0) {
            break; 
        }

        double pt[2] = {x, y};
        fwrite(pt, sizeof(double), 2, f);
    }

    fclose(f);
}

void run_henon_divergence(int num_iterations, double x0, double y0, double epsilon, const char *filepath) {
    FILE *f = fopen(filepath, "wb");
    if (!f) {
        perror("Erreur d'ouverture du fichier de divergence");
        return;
    }

    double x1 = x0;
    double y1 = y0;
    double x2 = x0 + epsilon;
    double y2 = y0;
    double dx = x1 - x2;
    double dy = y1 - y2;
    double delta = sqrt(dx * dx + dy * dy);

    double init_record[5] = {x1, y1, x2, y2, delta};
    fwrite(init_record, sizeof(double), 5, f);

    for (int i = 0; i < num_iterations; i++) {
        double x1_next = 1.0 - A_DEFAULT * x1 * x1 + y1;
        double y1_next = B_DEFAULT * x1;
        double x2_next = 1.0 - A_DEFAULT * x2 * x2 + y2;
        double y2_next = B_DEFAULT * x2;

        x1 = x1_next;
        y1 = y1_next;
        x2 = x2_next;
        y2 = y2_next;

        dx = x1 - x2;
        dy = y1 - y2;
        delta = sqrt(dx * dx + dy * dy);

        double record[5] = {x1, y1, x2, y2, delta};
        fwrite(record, sizeof(double), 5, f);
    }

    fclose(f);
}
