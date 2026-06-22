import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

enum AppThemeVariant { light, fuchsia, darkBlue, orange }

class ThemeProvider extends ChangeNotifier {
  AppThemeVariant _variant = AppThemeVariant.light;

  AppThemeVariant get variant => _variant;

  ThemeData get themeData {
    switch (_variant) {
      case AppThemeVariant.light:    return AppTheme.light;
      case AppThemeVariant.fuchsia:  return AppTheme.fuchsia;
      case AppThemeVariant.darkBlue: return AppTheme.darkBlue;
      case AppThemeVariant.orange:   return AppTheme.orange;
    }
  }

  void setVariant(AppThemeVariant v) {
    if (_variant == v) return;
    _variant = v;
    notifyListeners();
  }
}
