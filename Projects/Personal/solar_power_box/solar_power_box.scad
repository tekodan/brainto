// ============================================================================
// Caja Modular para Sistema Solar Portátil (Impresión 3D - Prusa MK3S)
// ============================================================================
// Configuración exacta según fotos reales del montaje:
//   1. Batería Gel 12V (acostada): 180 x 165 x 75 mm (bornes atrás integrados)
//   2. PWM 20A exterior (160 x 70 mm): queda 15 mm por encima de la batería
//   3. Inversor 500W (113 x 152 x 58 mm, +52 mm bornes atrás):
//      - Se coloca AL REVÉS (switch arriba a la izq.) encima de la batería.
//      - La ventana frontal se reduce 15 mm (1.5 cm) abajo por el solape del PWM.
//   4. Toma hembra de carro 12V (Ø 24.5 mm): a la derecha del inversor.
//   5. Cama Prusa MK3S (250 x 210 x 210 mm):
//      - Caja: 196 x 218 x 150 mm (rotar 90° en PrusaSlicer para X=250 mm).
// ============================================================================

parte = "todo"; // Opciones: "todo", "base", "bandeja", "tapa", "manija"

// --- Dimensiones generales de la caja (mm) ---
box_w = 196;      // Ancho total (cabe en Y=210 mm de MK3S)
box_d = 218;      // Largo/profundidad total (cabe en X=250 mm de MK3S, deja 53+ mm atrás)
box_h = 150.2;    // Alto total compacto (15.02 cm)
wall  = 3.2;      // Grosor de paredes
tol   = 0.4;      // Tolerancia de encaje

// --- Compartimento inferior (Batería acostada 180 x 165 x 75 mm) ---
bat_w = 180;
bat_d = 165;
bat_h = 75;
tray_z = 80.2;    // 80.2 - 3.2 = 77.0 mm (7.7 cm exactos) libres para la batería
pwm_top_z = 96.2; // Borde superior del PWM sobrepuesto (+16 mm sobre la bandeja)

// --- Inversor 500W invertido (113 x 152 x 58 mm + 52 mm bornes traseros) ---
inv_w = 113;
inv_h = 58;
inv_d = 152;
inv_win_w = 105;  // Ventana frontal del rack
inv_win_h = 43;   // 58 mm - 15 mm (1.5 cm reducido abajo por solape del PWM)

// --- Conector hembra de carro 12V (Ø 24.5 mm) ---
car_hole_d = 25.0;
car_cradle_l = 48;

// --- Controlador PWM 20A exterior (160 x 70 mm) ---
pwm_dx = 160;
pwm_dy = 70;
pwm_screw_d = 3.4;
pwm_cable_w = 64;
pwm_cable_h = 12;

// --- Entrada cable panel solar exterior ---
gland_d = 16.0;

$fn = 48;

// ============================================================================
// MÓDULO 1: BASE INFERIOR
// ============================================================================
module base_bateria() {
    upper_h = box_h - pwm_top_z - wall;
    pwm_cz = 19 + pwm_dy/2; // Tornillos inferiores z=19, superiores z=89

    difference() {
        union() {
            difference() {
                cube([box_w, box_d, box_h - wall]);
                translate([wall, wall, wall])
                    cube([box_w - 2*wall, box_d - 2*wall, box_h]);
            }

            // Separadores frontales (10 mm) para que tornillos/tuercas del PWM no toquen la batería
            bat_front_gap = 10.0;
            translate([wall, wall, wall])
                cube([18.0, bat_front_gap, 72]);
            translate([box_w - wall - 18.0, wall, wall])
                cube([18.0, bat_front_gap, 72]);

            // Costillas centradoras para batería acostada (180 x 165 mm)
            translate([wall, wall + bat_front_gap + 25, wall])
                cube([4.0, 105, 60]);
            translate([box_w - wall - 4.0, wall + bat_front_gap + 25, wall])
                cube([4.0, 105, 60]);
            translate([wall + 20, wall + bat_front_gap + bat_d + 2.0, wall])
                cube([box_w - 2*wall - 40, 4.0, 28]);

            // Repisas internas para apoyar la bandeja a z = tray_z (80 mm)
            ledge = 8;
            for (x = [wall, box_w - wall - ledge]) {
                translate([x, wall + 20, tray_z - 6])
                    cube([ledge, box_d - 2*wall - 40, 6]);
            }
            translate([wall, box_d - wall - ledge, tray_z - 6])
                cube([box_w - 2*wall, ledge, 6]);

            // Postes de esquina para tornillos M4 de la tapa
            post = 12;
            for (x = [wall, box_w - wall - post])
                for (y = [wall, box_d - wall - post])
                    translate([x, y, box_h - wall - 14])
                        cube([post, post, 14]);

            // Refuerzos exteriores para los 4 tornillos del PWM (160 x 70 mm)
            for (sx = [-1, 1]) for (sz = [-1, 1]) {
                translate([box_w/2 + sx*pwm_dx/2, -2, pwm_cz + sz*pwm_dy/2])
                    rotate([-90, 0, 0])
                        cylinder(d=10, h=wall + 4);
            }
        }

        // 1. Abertura frontal superior encima del PWM (desde z = 96 mm)
        translate([wall, -1, pwm_top_z])
            cube([box_w - 2*wall, wall + 2, upper_h + 1]);

        // 2. Agujeros para tornillos del PWM (160 x 70 mm)
        for (sx = [-1, 1]) for (sz = [-1, 1]) {
            translate([box_w/2 + sx*pwm_dx/2, -3, pwm_cz + sz*pwm_dy/2])
                rotate([-90, 0, 0])
                    cylinder(d=pwm_screw_d, h=wall + 8);
        }

        // 3. Ranura pasa-cables debajo del PWM
        translate([box_w/2 - pwm_cable_w/2, -1, 4])
            cube([pwm_cable_w, wall + 2, pwm_cable_h]);

        // 4. Agujeros M4 en postes de esquina para la tapa
        post = 12;
        for (x = [wall + post/2, box_w - wall - post/2])
            for (y = [wall + post/2, box_d - wall - post/2])
                translate([x, y, box_h - wall - 15])
                    cylinder(d=3.4, h=16);

        // 5. Ventilación trasera para el ventilador del inversor
        fan_cx = wall + 6 + inv_w/2;
        for (i = [-2 : 2]) {
            translate([fan_cx + i*12 - 3, box_d - wall - 1, tray_z + 10])
                cube([6, wall + 2, 42]);
        }

        // 6. Ventilación lateral izquierda para el disipador del inversor
        for (i = [0 : 5]) {
            translate([-1, 24 + i*26, tray_z + 12])
                cube([wall + 2, 12, 36]);
        }

        // 7. Entrada trasera PG9 para cable del panel solar vitrocerámico
        translate([box_w - 26, box_d - wall - 1, 24])
            rotate([-90, 0, 0])
                cylinder(d=gland_d, h=wall + 2);
    }
}

// ============================================================================
// MÓDULO 2: PANEL CENTRAL Y BANDEJA (Hueco reducido 1.5 cm abajo por PWM)
// ============================================================================
module bandeja_central() {
    tray_w = box_w - 2*wall - 2*tol;
    tray_d = box_d - 2*wall - 2*tol;
    face_z0 = pwm_top_z - tray_z; // 16 mm arriba del piso de la bandeja
    face_h = box_h - wall - pwm_top_z - tol; // Altura visible sobre el PWM

    inv_x0 = 6;
    inv_cx = inv_x0 + inv_w/2;
    car_cx = tray_w - 34;

    difference() {
        union() {
            // Piso de la bandeja (deja 46 mm atrás para los bornes de 52 mm + cables)
            cube([tray_w, tray_d - 46, wall]);

            // Panel frontal completo desde el piso (z=0) para imprimir sin soportes
            cube([tray_w, wall, face_z0 + face_h]);

            // Guías laterales del inversor
            translate([inv_x0 - 3, wall, wall])
                cube([3, inv_d - 16, 18]);
            translate([inv_x0 + inv_w + tol, wall, wall])
                cube([3, inv_d - 16, 18]);

            // Tope trasero del inversor (abierto en el centro para bornes de 52 mm)
            translate([inv_x0, wall + inv_d, wall])
                cube([22, 4, 18]);
            translate([inv_x0 + inv_w - 22, wall + inv_d, wall])
                cube([22, 4, 18]);

            // Cuna trasera para el conector hembra de carro (elevada sobre el PWM)
            translate([car_cx - 18, wall, wall])
                difference() {
                    cube([36, car_cradle_l, face_z0 + face_h/2 + 8]);
                    translate([18, -1, face_z0 + face_h/2])
                        rotate([-90, 0, 0])
                            cylinder(d=car_hole_d + 0.8, h=car_cradle_l + 2);
                }
        }

        // 1. Ventana frontal del inversor (reducida 15 mm abajo, 105 x 43 mm)
        translate([inv_cx - inv_win_w/2, -1, face_z0 + 2])
            cube([inv_win_w, wall + 2, inv_win_h]);

        // 2. Agujero frontal circular para conector hembra de carro (Ø 25.0 mm)
        translate([car_cx, -1, face_z0 + face_h/2])
            rotate([-90, 0, 0])
                cylinder(d=car_hole_d, h=wall + 2);

        // 3. Ranuras en la bandeja para cinchos del inversor
        for (y_slot = [38, 108]) {
            translate([inv_x0 - 4, y_slot, -1])
                cube([4, 14, wall + 2]);
            translate([inv_x0 + inv_w + 1, y_slot, -1])
                cube([4, 14, wall + 2]);
        }

        // 4. Ranura en la cuna del conector de carro para cincho
        translate([car_cx - 20, 22, face_z0 - 2])
            cube([40, 6, 4]);

        // 5. Paso de cables DC desde bornes traseros de batería hacia arriba
        translate([inv_cx - 26, tray_d - 72, -1])
            cube([52, 24, wall + 2]);
        translate([car_cx - 16, tray_d - 72, -1])
            cube([32, 24, wall + 2]);
    }
}

// ============================================================================
// MÓDULO 3: TAPA SUPERIOR VENTILADA
// ============================================================================
module tapa_superior() {
    difference() {
        union() {
            cube([box_w, box_d, wall]);
            translate([wall + tol, wall + tol, -3])
                difference() {
                    cube([box_w - 2*wall - 2*tol, box_d - 2*wall - 2*tol, 3]);
                    translate([4, 4, -1])
                        cube([box_w - 2*wall - 2*tol - 8, box_d - 2*wall - 2*tol - 8, 5]);
                }
        }

        for (i = [0 : 6]) {
            translate([16 + i*14, 24, -1])
                cube([6, 58, wall + 2]);
            translate([16 + i*14, box_d - 82, -1])
                cube([6, 58, wall + 2]);
        }

        for (hx = [box_w/2 - 52, box_w/2 + 52])
            for (hy = [box_d/2 - 7, box_d/2 + 7])
                translate([hx, hy, -4])
                    cylinder(d=5.4, h=wall + 6);

        post = 12;
        for (x = [wall + post/2, box_w - wall - post/2])
            for (y = [wall + post/2, box_d - wall - post/2])
                translate([x, y, -4])
                    cylinder(d=4.4, h=wall + 6);
    }
}

// ============================================================================
// MÓDULO 4: MANIJA REFORZADA (Imprimir acostada de lado)
// ============================================================================
module manija_reforzada() {
    span = 132;
    foot_l = 28;
    foot_w = 24;
    foot_h = 6;
    arch_h = 46;
    grip_t = 12;

    difference() {
        union() {
            cube([foot_l, foot_w, foot_h]);
            translate([span - foot_l, 0, 0])
                cube([foot_l, foot_w, foot_h]);

            hull() {
                translate([foot_l - 14, 0, 0]) cube([14, foot_w, foot_h]);
                translate([foot_l - 6, 0, arch_h - grip_t]) cube([16, foot_w, grip_t]);
            }
            hull() {
                translate([span - foot_l, 0, 0]) cube([14, foot_w, foot_h]);
                translate([span - foot_l - 10, 0, arch_h - grip_t]) cube([16, foot_w, grip_t]);
            }

            translate([foot_l - 6, 0, arch_h - grip_t])
                cube([span - 2*foot_l + 12, foot_w, grip_t]);
        }

        for (hx = [span/2 - 52, span/2 + 52])
            for (hy = [foot_w/2 - 7, foot_w/2 + 7])
                translate([hx, hy, -1])
                    cylinder(d=5.4, h=foot_h + 2);
    }
}

if (parte == "base") {
    base_bateria();
} else if (parte == "bandeja") {
    bandeja_central();
} else if (parte == "tapa") {
    tapa_superior();
} else if (parte == "manija") {
    rotate([90, 0, 0]) manija_reforzada();
} else {
    color("SlateGray") base_bateria();
    color("Orange", 0.9) translate([wall + tol, wall + tol, tray_z]) bandeja_central();
    color("LightSteelBlue", 0.7) translate([0, 0, box_h - wall + 12]) tapa_superior();
    color("OrangeRed") translate([box_w/2 - 66, box_d/2 - 12, box_h + 12]) manija_reforzada();
}
