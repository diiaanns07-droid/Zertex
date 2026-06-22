import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:google_fonts/google_fonts.dart';

// ── Dynamic color system (ThemeExtension) ─────────────────────────────────────
class AppColors extends ThemeExtension<AppColors> {
  final Color bg, surface, surface2, surface3;
  final Color primary, primaryDk, primaryLt;
  final Color cardDark, cardDarker, cardLight;
  final Color green, amber, red;
  final Color t1, t2, t3, t4;
  final Color border, borderMd, illBg;
  final bool isDark;

  const AppColors({
    required this.bg,
    required this.surface,
    required this.surface2,
    required this.surface3,
    required this.primary,
    required this.primaryDk,
    required this.primaryLt,
    required this.cardDark,
    required this.cardDarker,
    required this.cardLight,
    required this.green,
    required this.amber,
    required this.red,
    required this.t1,
    required this.t2,
    required this.t3,
    required this.t4,
    required this.border,
    required this.borderMd,
    required this.illBg,
    this.isDark = false,
  });

  @override
  AppColors copyWith({
    Color? bg, Color? surface, Color? surface2, Color? surface3,
    Color? primary, Color? primaryDk, Color? primaryLt,
    Color? cardDark, Color? cardDarker, Color? cardLight,
    Color? green, Color? amber, Color? red,
    Color? t1, Color? t2, Color? t3, Color? t4,
    Color? border, Color? borderMd, Color? illBg, bool? isDark,
  }) => AppColors(
    bg:         bg         ?? this.bg,
    surface:    surface    ?? this.surface,
    surface2:   surface2   ?? this.surface2,
    surface3:   surface3   ?? this.surface3,
    primary:    primary    ?? this.primary,
    primaryDk:  primaryDk  ?? this.primaryDk,
    primaryLt:  primaryLt  ?? this.primaryLt,
    cardDark:   cardDark   ?? this.cardDark,
    cardDarker: cardDarker ?? this.cardDarker,
    cardLight:  cardLight  ?? this.cardLight,
    green:      green      ?? this.green,
    amber:      amber      ?? this.amber,
    red:        red        ?? this.red,
    t1:         t1         ?? this.t1,
    t2:         t2         ?? this.t2,
    t3:         t3         ?? this.t3,
    t4:         t4         ?? this.t4,
    border:     border     ?? this.border,
    borderMd:   borderMd   ?? this.borderMd,
    illBg:      illBg      ?? this.illBg,
    isDark:     isDark     ?? this.isDark,
  );

  @override
  AppColors lerp(ThemeExtension<AppColors>? other, double t) => this;

  static AppColors of(BuildContext context) =>
      Theme.of(context).extension<AppColors>() ?? light;

  // ── Light ───────────────────────────────────────────────────────────────────
  static const light = AppColors(
    bg:         Color(0xFFF4F6FA),
    surface:    Color(0xFFFFFFFF),
    surface2:   Color(0xFFF0F4F8),
    surface3:   Color(0xFFE8EEF5),
    primary:    Color(0xFF3B6FE8),
    primaryDk:  Color(0xFF2A52C9),
    primaryLt:  Color(0xFF6B95FF),
    cardDark:   Color(0xFF4B5A6E),
    cardDarker: Color(0xFF2D3A4A),
    cardLight:  Color(0xFFEDF2F7),
    green:      Color(0xFF38A169),
    amber:      Color(0xFFF59E0B),
    red:        Color(0xFFEF4444),
    t1:         Color(0xFF1A202C),
    t2:         Color(0xFF4A5568),
    t3:         Color(0xFF718096),
    t4:         Color(0xFFA0AEC0),
    border:     Color(0xFFE2E8F0),
    borderMd:   Color(0xFFCBD5E0),
    illBg:      Color(0xFFCDD9F0),
    isDark:     false,
  );

  // ── Fuchsia (Фуксия) ────────────────────────────────────────────────────────
  static const fuchsia = AppColors(
    bg:         Color(0xFF0D0011),
    surface:    Color(0xFF1A0022),
    surface2:   Color(0xFF240030),
    surface3:   Color(0xFF300040),
    primary:    Color(0xFFE91E8C),
    primaryDk:  Color(0xFFC2185B),
    primaryLt:  Color(0xFFFF4DB8),
    cardDark:   Color(0xFF3D0050),
    cardDarker: Color(0xFF200030),
    cardLight:  Color(0xFF1F0028),
    green:      Color(0xFF4CAF50),
    amber:      Color(0xFFF59E0B),
    red:        Color(0xFFEF4444),
    t1:         Color(0xFFF8E6FF),
    t2:         Color(0xFFCC99E6),
    t3:         Color(0xFF8855AA),
    t4:         Color(0xFF553366),
    border:     Color(0xFF3D1155),
    borderMd:   Color(0xFF5A2277),
    illBg:      Color(0xFF3D0055),
    isDark:     true,
  );

  // ── Dark Blue / Black (Темно-синий) ─────────────────────────────────────────
  static const darkBlue = AppColors(
    bg:         Color(0xFF020408),
    surface:    Color(0xFF08101A),
    surface2:   Color(0xFF0F1C2E),
    surface3:   Color(0xFF162538),
    primary:    Color(0xFF2979FF),
    primaryDk:  Color(0xFF0D47A1),
    primaryLt:  Color(0xFF82B1FF),
    cardDark:   Color(0xFF1A2A3E),
    cardDarker: Color(0xFF0A1624),
    cardLight:  Color(0xFF0A1828),
    green:      Color(0xFF4CAF50),
    amber:      Color(0xFFF59E0B),
    red:        Color(0xFFEF4444),
    t1:         Color(0xFFE2EAF8),
    t2:         Color(0xFF7BA7CC),
    t3:         Color(0xFF3D6B8E),
    t4:         Color(0xFF1E3D55),
    border:     Color(0xFF102030),
    borderMd:   Color(0xFF1C3248),
    illBg:      Color(0xFF102030),
    isDark:     true,
  );

  // ── Orange / Gold (Оранжевый) ───────────────────────────────────────────────
  static const orange = AppColors(
    bg:         Color(0xFF0D0800),
    surface:    Color(0xFF1A1100),
    surface2:   Color(0xFF241800),
    surface3:   Color(0xFF2E2000),
    primary:    Color(0xFFFF6D00),
    primaryDk:  Color(0xFFE65100),
    primaryLt:  Color(0xFFFF9E40),
    cardDark:   Color(0xFF3D2800),
    cardDarker: Color(0xFF201500),
    cardLight:  Color(0xFF1F1400),
    green:      Color(0xFF4CAF50),
    amber:      Color(0xFFFFB300),
    red:        Color(0xFFEF4444),
    t1:         Color(0xFFFFF3E0),
    t2:         Color(0xFFDDAA55),
    t3:         Color(0xFF8B6020),
    t4:         Color(0xFF553B10),
    border:     Color(0xFF3D2200),
    borderMd:   Color(0xFF5A3300),
    illBg:      Color(0xFF3D2200),
    isDark:     true,
  );
}

// ── Shorthand extension ───────────────────────────────────────────────────────
extension ThemeX on BuildContext {
  AppColors get colors => AppColors.of(this);
}

// ── Legacy constants (kept for backward compatibility during migration) ────────
class LC {
  LC._();
  static const bg         = Color(0xFFF4F6FA);
  static const surface    = Color(0xFFFFFFFF);
  static const surface2   = Color(0xFFF0F4F8);
  static const surface3   = Color(0xFFE8EEF5);
  static const primary    = Color(0xFF3B6FE8);
  static const primaryDk  = Color(0xFF2A52C9);
  static const primaryLt  = Color(0xFF6B95FF);
  static const cardDark   = Color(0xFF4B5A6E);
  static const cardDarker = Color(0xFF2D3A4A);
  static const cardLight  = Color(0xFFEDF2F7);
  static const green      = Color(0xFF38A169);
  static const amber      = Color(0xFFF59E0B);
  static const red        = Color(0xFFEF4444);
  static const t1         = Color(0xFF1A202C);
  static const t2         = Color(0xFF4A5568);
  static const t3         = Color(0xFF718096);
  static const t4         = Color(0xFFA0AEC0);
  static const border     = Color(0xFFE2E8F0);
  static const borderMd   = Color(0xFFCBD5E0);
  static const illBg      = Color(0xFFCDD9F0);
}

// ── AppTheme ──────────────────────────────────────────────────────────────────
class AppTheme {
  AppTheme._();

  static ThemeData _build({
    required AppColors c,
    required Brightness brightness,
  }) {
    final base = brightness == Brightness.dark
        ? ThemeData.dark(useMaterial3: true)
        : ThemeData.light(useMaterial3: true);
    return base.copyWith(
      extensions: [c],
      scaffoldBackgroundColor: c.bg,
      colorScheme: ColorScheme(
        brightness: brightness,
        primary: c.primary,
        onPrimary: Colors.white,
        secondary: c.primaryLt,
        onSecondary: Colors.white,
        surface: c.surface,
        onSurface: c.t1,
        error: c.red,
        onError: Colors.white,
        outline: c.border,
      ),
      textTheme: GoogleFonts.interTextTheme(base.textTheme).apply(
        bodyColor: c.t1,
        displayColor: c.t1,
      ),
      appBarTheme: AppBarTheme(
        backgroundColor: c.surface,
        surfaceTintColor: Colors.transparent,
        elevation: 0,
        titleTextStyle: TextStyle(
          color: c.t1, fontSize: 16, fontWeight: FontWeight.w600,
        ),
        iconTheme: IconThemeData(color: c.t2),
        systemOverlayStyle: SystemUiOverlayStyle(
          statusBarColor: Colors.transparent,
          statusBarIconBrightness:
              brightness == Brightness.dark ? Brightness.light : Brightness.dark,
        ),
      ),
      dividerColor: c.border,
      cardTheme: CardThemeData(
        color: c.surface,
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: const BorderRadius.all(Radius.circular(16)),
          side: BorderSide(color: c.border),
        ),
      ),
      tabBarTheme: TabBarThemeData(
        labelColor: c.primary,
        unselectedLabelColor: c.t3,
        indicatorColor: c.primary,
        dividerColor: c.border,
      ),
      progressIndicatorTheme: ProgressIndicatorThemeData(color: c.primary),
      checkboxTheme: CheckboxThemeData(
        fillColor: WidgetStateProperty.resolveWith((s) =>
            s.contains(WidgetState.selected) ? c.green : Colors.transparent),
        side: BorderSide(color: c.t3, width: 1.5),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
      ),
      bottomNavigationBarTheme: BottomNavigationBarThemeData(
        backgroundColor: c.surface,
        selectedItemColor: c.primary,
        unselectedItemColor: c.t4,
        elevation: 0,
        type: BottomNavigationBarType.fixed,
        showSelectedLabels: false,
        showUnselectedLabels: false,
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: c.surface2,
        hintStyle: TextStyle(color: c.t3, fontSize: 14),
        border: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: c.border),
        ),
        enabledBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: c.border),
        ),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(14),
          borderSide: BorderSide(color: c.primary, width: 1.5),
        ),
        contentPadding:
            const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      ),
    );
  }

  static ThemeData get light    => _build(c: AppColors.light,    brightness: Brightness.light);
  static ThemeData get fuchsia  => _build(c: AppColors.fuchsia,  brightness: Brightness.dark);
  static ThemeData get darkBlue => _build(c: AppColors.darkBlue, brightness: Brightness.dark);
  static ThemeData get orange   => _build(c: AppColors.orange,   brightness: Brightness.dark);
}
