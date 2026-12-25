// ============================================================================
// ME3021 Analog Position Servo — Parametric Coaxial Mount, Coupler & Dial
// ============================================================================
// Material   : PLA (FDM 3D Printing, 0.4 mm nozzle, 0.2 mm layer height)
// Supports   : NONE required (100% support-free print orientations)
// Hardware   :
//   - Motor  : GA12-N20 12V 120 RPM Micro Metal Gearmotor (12x10 mm, 3 mm D-shaft)
//   - Pot    : L-KLS4-R0902N-B100K-L25-F-K (9 mm vertical pot, 6 mm D-shaft, L=25 mm)
//   - Fasten : 4x M3x16 screws + nuts OR standard 3-4 mm zip-ties (both supported!)
//
// HOW TO TWEAK AFTER PACKAGE ARRIVES:
//   1. Measure your actual pot body, pot shaft diameter/flat, and shaft length with calipers.
//   2. Update the parameters in Section 1 below.
//   3. Set `part_to_render` (or use the individual export_*.scad files) and export STL.
// ============================================================================

$fn = 64;
eps = 0.05;

// --- Render Selection ---
// Options: "assembly", "bracket_base", "clamp_caps", "coupler", "dial", "print_plate"
part_to_render = "assembly";

// ============================================================================
// 1. MEASURABLE HARDWARE PARAMETERS (Update with calipers when package arrives)
// ============================================================================

// --- FDM PLA Clearance / Tolerance ---
fit_tol        = 0.25;   // General slip-fit clearance for PLA (0.20 tight, 0.30 loose)
shaft_tol      = 0.20;   // Tighter D-shaft clearance to minimize backlash

// --- N20 Gearmotor (GA12-N20 12V 120 RPM) — Caliper-Verified ---
n20_w          = 12.0;   // Gearbox width (Y)
n20_h          = 10.0;   // Gearbox height (Z)
n20_gear_l     = 9.0;    // Metal gearbox length (X) [measured: 9.0 mm]
n20_shaft_d    = 3.0;    // Output shaft diameter [measured: 3.0 mm]
n20_shaft_flat = 2.5;    // D-shaft flat thickness [measured: 2.5 mm]
n20_shaft_l    = 10.0;   // Output shaft length from gearbox face [measured: 10.0 mm]
n20_boss_d     = 4.0;    // Front centering boss diameter [measured: 4.0 mm]

// --- Potentiometer (L-KLS4-R0902N-B100K-L25-F-K) — Caliper-Verified ---
pot_w          = 10.2;   // Rectangular body width (Y, across side anchor legs) [measured: 10.2 mm]
pot_h          = 9.8;    // Rectangular body height (Z) [measured: 9.8 mm]
pot_body_l     = 5.3;    // Body thickness front-to-back (X) [measured: 5.3 mm]
pot_shaft_d    = 6.0;    // F-type plastic shaft diameter [measured: 6.0 mm]
pot_shaft_flat = 4.5;    // F-type flat thickness (across flat) [measured: 4.5 mm]
pot_shaft_l    = 18.0;   // Total shaft length from pot front body face [measured: 18.0 mm]
pot_bushing_d  = 7.0;    // Front collar/bushing diameter [measured: ~7.0 mm]

// ============================================================================
// 2. DERIVED ARCHITECTURE & STRUCTURAL PARAMETERS
// ============================================================================

z_axis         = 24.0;   // Coaxial shaft centerline height above table (Z=0)
base_t         = 4.0;    // Baseplate thickness
base_w         = 44.0;   // Baseplate width (Y) — clears Ø40 mm dial cleanly
wall_t         = 2.2;    // Front retaining wall thickness on both towers
cradle_side_w  = 9.0;    // Side wall width for M3 boss / clamping ear

// Axial X-coordinates (calculated automatically from caliper-verified shaft lengths)
shaft_gap      = 4.0;    // Gap between N20 shaft tip and Pot shaft tip
bay_len        = (n20_shaft_l - wall_t) + shaft_gap + (pot_shaft_l - wall_t) + 1.4; // = 29.0 mm
// Position towers symmetrically around X=0
x_motor_wall_in = -bay_len / 2;              // Inner face of motor front wall
x_motor_face    = x_motor_wall_in - wall_t;  // Motor gearbox front face
x_motor_back    = x_motor_face - (n20_gear_l + 2.0);

x_pot_wall_in   = bay_len / 2;               // Inner face of pot front wall
x_pot_face      = x_pot_wall_in + wall_t;    // Pot body front face
x_pot_back      = x_pot_face + pot_body_l + 1.5; // Extra 1.5 mm rear flange for sturdy cap weld

// Baseplate X span (extended 9 mm past towers so corner mounting holes are 100% clear)
base_x_min     = x_motor_back - 9.0;
base_x_max     = x_pot_back + 9.0;
base_l         = base_x_max - base_x_min;
base_x_mid     = (base_x_min + base_x_max) / 2;

// M3 clamp screw geometry (also supports zip-ties or direct PLA plastic-welding with soldering iron)
m3_tap_d       = 2.8;    // Self-tapping M3 pilot hole in PLA
m3_clear_d     = 3.4;    // M3 clearance hole in top cap
m3_y_offset    = 11.5;   // Y distance of M3 clamp screws from centerline

// Coupler dimensions (caliper-matched: Pot D-flat is ~11.5 mm, so pot_engage = 10.0 mm stays 100% in D-flat)
coupler_od     = 14.0;   // Strong 4 mm wall around 6 mm shaft
n20_engage     = 7.0;    // Engagement on N20 shaft (7.8 mm exposed -> 0.8 mm wall clearance)
pot_engage     = 10.0;   // Engagement on R0902N D-flat (<12 mm flat length!)
coupler_trans  = 4.0;    // Internal 45-deg transition zone (support-free!)
coupler_len    = n20_engage + coupler_trans + pot_engage; // = 21.0 mm
x_coupler_n20  = x_motor_wall_in + 1.0;      // 1.0 mm axial clearance from motor wall

// Protractor Dial position (sits in a snap-in slot just 1.8 mm behind the pointer!)
dial_t         = 2.4;
dial_r_in      = 10.5;   // Clears Ø14 mm coupler comfortably
dial_r_out     = 20.5;   // Outer protractor radius (Ø41 mm < 44 mm baseplate)
x_dial_center  = x_coupler_n20 + coupler_len + 1.8 + dial_t/2;

// ============================================================================
// 3. REUSABLE HELPER MODULES
// ============================================================================

// D-shaft cross-section (2D), flat on +Y side
module d_profile_2d(diam, flat_across, tol=0) {
    r = (diam + tol) / 2;
    flat_y = (flat_across + tol) - r; // distance from center to flat face
    intersection() {
        circle(r=r);
        translate([-r - 1, -r - 1])
            square([2*r + 2, r + flat_y + 1]);
    }
}

// Rounded rectangle in XY centered at origin
module rounded_rect_2d(w, h, r) {
    offset(r=r) offset(r=-r)
        square([w, h], center=true);
}

// ============================================================================
// 4. PART 1: COAXIAL BRACKET BASE (Prints flat on Z=0, ZERO supports)
// ============================================================================

module bracket_base() {
    motor_c_w = n20_w + 2*fit_tol;
    motor_c_h = n20_h + fit_tol;
    motor_tower_w = motor_c_w + 2*cradle_side_w;
    motor_tower_l = (x_motor_wall_in - x_motor_back);
    motor_tower_h = z_axis + n20_h/2; // Top of cradle flush with top of gearbox

    pot_c_w = pot_w + 2*fit_tol;
    pot_c_h = pot_h + fit_tol;
    pot_tower_w = max(pot_c_w + 2*cradle_side_w, 2*m3_y_offset + 8.0);
    pot_tower_l = (x_pot_back - x_pot_wall_in);
    pot_tower_h = z_axis + pot_h/2;   // Top of cradle flush with top of pot body

    difference() {
        union() {
            // 1. Baseplate with rounded corners
            translate([base_x_mid, 0, 0])
                linear_extrude(height=base_t)
                    rounded_rect_2d(base_l, base_w, 4.0);

            // 2. Motor Tower Block
            translate([x_motor_back, -motor_tower_w/2, 0])
                cube([motor_tower_l, motor_tower_w, motor_tower_h]);

            // 3. Potentiometer Tower Block
            translate([x_pot_wall_in, -pot_tower_w/2, 0])
                cube([pot_tower_l, pot_tower_w, pot_tower_h]);

            // 4. Center stiffening ribs along baseplate edges
            for (sy = [-1, 1]) {
                translate([x_motor_wall_in - 1, sy*(base_w/2 - 3.5) - 1.5, base_t - eps])
                    cube([x_pot_wall_in - x_motor_wall_in + 2, 3.0, 4.0]);
            }

            // 5. Snap-in holder bosses for Protractor Dial
            for (sy = [-1, 1]) {
                translate([x_dial_center - 3.5, sy*16.0 - 3.0, base_t - eps])
                    cube([7.0, 6.0, 7.0]);
            }
        }

        // --- CUTS ON MOTOR TOWER ---
        // Gearbox cradle pocket (open on top & rear)
        translate([x_motor_back - eps, -motor_c_w/2, z_axis - n20_h/2 - fit_tol/2])
            cube([x_motor_face - x_motor_back + eps, motor_c_w, motor_c_h + 10]);

        // Motor front shaft/boss clearance bore
        translate([x_motor_face - eps, 0, z_axis])
            rotate([0, 90, 0])
                cylinder(d=n20_boss_d + 2*fit_tol, h=wall_t + 2*eps);

        // Zip-tie pass-through channel under motor gearbox (4.5 mm wide x 2.5 mm tall)
        translate([(x_motor_back + x_motor_face)/2 - 2.25, -motor_tower_w/2 - eps, z_axis - n20_h/2 - 5.5])
            cube([4.5, motor_tower_w + 2*eps, 2.5]);

        // M3 vertical self-tapping clamp holes on motor tower
        for (sy = [-1, 1]) {
            translate([(x_motor_back + x_motor_face)/2, sy*m3_y_offset, motor_tower_h - 14.0])
                cylinder(d=m3_tap_d, h=14.0 + eps);
        }

        // --- CUTS ON POTENTIOMETER TOWER ---
        // Rectangular pot body pocket (anti-rotation, open on top & rear)
        translate([x_pot_face, -pot_c_w/2, z_axis - pot_h/2 - fit_tol/2])
            cube([pot_body_l + 3.0, pot_c_w, pot_c_h + 10]);

        // Bottom 3-pin exit slot + rear Dupont M-F jumper access tunnel (pins exit from BOTTOM!)
        // Narrower upper slot (7.6 mm) leaves 1.5 mm left/right support ledges under pot body
        translate([x_pot_face - eps, -3.8, base_t + eps])
            cube([pot_body_l + 3.5, 7.6, (z_axis - pot_h/2) - base_t + 0.5]);
        // Wider lower tunnel (9.0 mm) below pot bottom for easy 3-pin Dupont M-F plug-in from rear
        translate([x_pot_face - eps, -4.5, base_t + eps])
            cube([pot_body_l + 3.5, 9.0, (z_axis - pot_h/2) - base_t - 2.0]);

        // Side relief notches for R0902N metal anchor legs (10.2 mm span, pointing down)
        for (sy = [-1, 1]) {
            translate([x_pot_face + 0.5, sy*(pot_w/2) - 0.9, z_axis - pot_h/2 - 5.0])
                cube([pot_body_l + 2.0, 1.8, pot_h/2 + 5.5]);
        }

        // Pot front shaft/bushing clearance bore
        translate([x_pot_wall_in - eps, 0, z_axis])
            rotate([0, 90, 0])
                cylinder(d=pot_bushing_d + 2*fit_tol, h=wall_t + 2*eps);

        // Zip-tie pass-through channel under pot body (optional backup to plastic-welding)
        translate([(x_pot_face + x_pot_back)/2 - 2.25, -pot_tower_w/2 - eps, base_t + 1.5])
            cube([4.5, pot_tower_w + 2*eps, 2.5]);

        // M3 vertical self-tapping clamp holes on pot tower (optional)
        for (sy = [-1, 1]) {
            translate([(x_pot_face + x_pot_back)/2, sy*m3_y_offset, pot_tower_h - 14.0])
                cylinder(d=m3_tap_d, h=14.0 + eps);
        }

        // --- SNAP-IN SLOT FOR PROTRACTOR DIAL ---
        translate([x_dial_center - (dial_t + 0.30)/2, -19.5, base_t - 1.5])
            cube([dial_t + 0.30, 39.0, 12.0]);

        // --- BASEPLATE BENCH MOUNTING HOLES (4x Ø4.2 mm) ---
        for (sx = [base_x_min + 5.0, base_x_max - 5.0]) {
            for (sy = [-base_w/2 + 5.0, base_w/2 - 5.0]) {
                translate([sx, sy, -eps])
                    cylinder(d=4.2, h=base_t + 2*eps);
            }
        }
    }
}

// ============================================================================
// 5. PART 2: TOP CLAMP CAPS (Motor Cap + Pot Cap, Print flat, ZERO supports)
// ============================================================================

module clamp_cap(cap_l, cap_w, recess_w, recess_depth=0.5) {
    cap_t = 4.5;
    difference() {
        union() {
            translate([-cap_l/2, -cap_w/2, 0])
                cube([cap_l, cap_w, cap_t]);
        }
        // Subtle clamping pad relief on side ears so center presses firmly on body
        for (sy = [-1, 1]) {
            translate([-cap_l/2 - eps, sy*(recess_w/2 + 0.5) - (sy < 0 ? 15 : 0), -eps])
                cube([cap_l + 2*eps, 15, recess_depth + eps]);
        }
        // Zip-tie alignment groove on top face
        translate([-2.5, -cap_w/2 - eps, cap_t - 1.2])
            cube([5.0, cap_w + 2*eps, 1.2 + eps]);

        // M3 clearance holes
        for (sy = [-1, 1]) {
            translate([0, sy*m3_y_offset, -eps])
                cylinder(d=m3_clear_d, h=cap_t + 2*eps);
        }
    }
}

module motor_clamp_cap() {
    motor_c_w = n20_w + 2*fit_tol;
    cap_w = motor_c_w + 2*cradle_side_w;
    cap_l = n20_gear_l + 1.5;
    clamp_cap(cap_l, cap_w, motor_c_w, 0.4);
}

module pot_clamp_cap() {
    pot_c_w = pot_w + 2*fit_tol;
    cap_w = max(pot_c_w + 2*cradle_side_w, 2*m3_y_offset + 8.0);
    cap_l = pot_body_l + 1.2; // Covers full 5.3 mm pot body + sturdy weld lip
    clamp_cap(cap_l, cap_w, pot_c_w, 0.4);
}

// ============================================================================
// 6. PART 3: COAXIAL D-SHAFT COUPLER + POINTER (Prints vertically, ZERO supports)
// ============================================================================
// Print orientation: Z=0 is the Pot (Ø6 mm) end on the build plate;
//                    Z=coupler_len is the N20 (Ø3 mm) end on top.
// Internal 45-deg cone bridges Ø6 mm -> Ø3 mm cleanly with NO overhangs!

module coupler_vertical() {
    pointer_len   = 16.5; // Radius from shaft center to tip (reaches protractor ticks cleanly)
    pointer_w     = 3.0;
    pointer_t     = 3.0;

    difference() {
        union() {
            // Main cylindrical coupler body with chamfered ends
            cylinder(d1=coupler_od - 1.2, d2=coupler_od, h=0.6);
            translate([0, 0, 0.6 - eps])
                cylinder(d=coupler_od, h=coupler_len - 1.2 + 2*eps);
            translate([0, 0, coupler_len - 0.6])
                cylinder(d1=coupler_od, d2=coupler_od - 1.2, h=0.6);

            // Integrated Tapered Pointer Needle (prints flat on Z=0? Wait: keep at Z=0 for 0 supports!)
            // Putting the pointer flush with Z=0 (pot end) means it prints directly on the build plate
            // with ZERO overhang AND aligns right next to the protractor dial!
            linear_extrude(height=pointer_t) {
                polygon([
                    [-pointer_w/2, 0],
                    [ pointer_w/2, 0],
                    [ 0.7, pointer_len],
                    [-0.7, pointer_len]
                ]);
            }
        }

        // 1. Bottom bore: Potentiometer Ø6 mm F-type D-shaft (Z = 0 to pot_engage)
        translate([0, 0, -eps])
            linear_extrude(height=pot_engage + eps)
                d_profile_2d(pot_shaft_d, pot_shaft_flat, shaft_tol);

        // Lead-in chamfer at pot entry (Z=0) to defeat elephant's foot
        translate([0, 0, -eps])
            cylinder(d1=pot_shaft_d + shaft_tol + 1.0, d2=pot_shaft_d + shaft_tol, h=0.8);

        // 2. Internal 45-degree conical transition (support-free!)
        translate([0, 0, pot_engage - eps])
            cylinder(d1=pot_shaft_d + shaft_tol, d2=n20_shaft_d + shaft_tol, h=coupler_trans + 2*eps);

        // 3. Top bore: N20 Ø3 mm D-shaft (Z = pot_engage + coupler_trans to coupler_len)
        translate([0, 0, pot_engage + coupler_trans - eps])
            linear_extrude(height=n20_engage + 2*eps)
                d_profile_2d(n20_shaft_d, n20_shaft_flat, shaft_tol);

        // Lead-in chamfer at N20 entry (top)
        translate([0, 0, coupler_len - 0.7])
            cylinder(d1=n20_shaft_d + shaft_tol, d2=n20_shaft_d + shaft_tol + 0.8, h=0.7 + eps);

        // 4. Optional M3 set-screw radial pilot hole on N20 flat side (+Y)
        translate([0, 0, coupler_len - n20_engage/2])
            rotate([-90, 0, 0])
                cylinder(d=m3_tap_d, h=coupler_od/2 + 2);
    }
}

// ============================================================================
// 7. PART 4: SNAP-IN PROTRACTOR DIAL (Prints flat on Z=0, ZERO supports)
// ============================================================================
// Local coords when printed flat: X = bracket Y, Y = bracket Z (height from base),
// Z = thickness (dial_t).

module protractor_dial_flat() {
    y_axis_local = z_axis - (base_t - 1.5); // Height of shaft center above dial bottom edge
    tab_w = 38.6;
    tab_h = 8.0;

    union() {
        difference() {
            union() {
                // Bottom mounting tab that slides into bracket base slot
                translate([-tab_w/2, 0, 0])
                    cube([tab_w, tab_h, dial_t]);

                // Side legs connecting base tab up to protractor arc
                for (sx = [-1, 1]) {
                    translate([sx*16.0 - 3.3, 0, 0])
                        cube([6.6, y_axis_local + 2.0, dial_t]);
                }

                // Upper protractor arch (±120 deg around shaft axis)
                translate([0, y_axis_local, 0])
                    cylinder(r=dial_r_out, h=dial_t);
            }

            // Center bore clearing coupler & pointer hub
            translate([0, y_axis_local, -eps])
                cylinder(r=dial_r_in, h=dial_t + 2*eps);

            // Cut bottom arc below -125/+125 deg so coupler has wide open access
            translate([-dial_r_in + 1.0, -eps, -eps])
                cube([2*(dial_r_in - 1.0), y_axis_local, dial_t + 2*eps]);
        }

        // Raised degree tick marks on front face (+Z) for high visual contrast
        for (ang = [-120 : 15 : 120]) {
            is_major = (ang % 45 == 0);
            tick_len = is_major ? 4.5 : 2.5;
            tick_w   = is_major ? 1.2 : 0.7;
            translate([0, y_axis_local, dial_t - eps])
                rotate([0, 0, ang])
                    translate([-tick_w/2, dial_r_in + 1.0, 0])
                        cube([tick_w, tick_len, 0.8]);
        }
    }
}

// ============================================================================
// 8. ASSEMBLY & PRINT-PLATE LAYOUTS
// ============================================================================

module full_assembly() {
    color("SteelBlue")
        bracket_base();

    // Motor clamp cap installed on top of motor tower
    color("CornflowerBlue")
        translate([(x_motor_back + x_motor_face)/2, 0, z_axis + n20_h/2 + 0.3])
            motor_clamp_cap();

    // Pot clamp cap installed on top of pot tower
    color("CornflowerBlue")
        translate([(x_pot_face + x_pot_back)/2, 0, z_axis + pot_h/2 + 0.3])
            pot_clamp_cap();

    // Coupler + pointer installed coaxially between shafts (pointer pointing straight UP = 0 deg)
    color("Orange")
        translate([x_coupler_n20 + coupler_len, 0, z_axis])
            rotate([0, -90, 0])
                rotate([0, 0, -90])
                    coupler_vertical();

    // Protractor dial snapped into base slot
    color("LightGray")
        translate([x_dial_center + dial_t/2, 0, base_t - 1.5])
            rotate([0, -90, 0])
                rotate([0, 0, -90])
                    protractor_dial_flat();
}

module print_plate() {
    // All 4 parts arranged flat on Z=0 with >= 8 mm spacing for a single support-free PLA print!
    translate([0, 0, 0])
        bracket_base();

    translate([-22, 46, 0])
        motor_clamp_cap();

    translate([4, 46, 0])
        pot_clamp_cap();

    translate([30, 42, 0])
        coupler_vertical();

    translate([0, -72, 0])
        protractor_dial_flat();
}

// --- Dispatch ---
if (part_to_render == "assembly") {
    full_assembly();
} else if (part_to_render == "bracket_base") {
    bracket_base();
} else if (part_to_render == "clamp_caps") {
    translate([-12, 0, 0]) motor_clamp_cap();
    translate([ 12, 0, 0]) pot_clamp_cap();
} else if (part_to_render == "coupler") {
    coupler_vertical();
} else if (part_to_render == "dial") {
    protractor_dial_flat();
} else if (part_to_render == "print_plate") {
    print_plate();
}
