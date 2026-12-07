import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import '../theme/nati_tokens.dart';

/// Sticky glass header like the A1 app's page-header (blur 14, 72% surface).
class AppHeader extends StatelessWidget {
  const AppHeader({super.key, required this.onToggleTheme, this.onLogoLongPress});

  final VoidCallback onToggleTheme;
  final VoidCallback? onLogoLongPress;

  @override
  Widget build(BuildContext context) {
    final t = NatiTheme.of(context);
    final size = MediaQuery.sizeOf(context);
    final compact = size.width < 600 || size.height < 500; // phones, incl. landscape

    return ClipRect(
      child: BackdropFilter(
        filter: ui.ImageFilter.blur(sigmaX: 14, sigmaY: 14),
        child: Container(
          decoration: BoxDecoration(color: t.glass, border: Border(bottom: BorderSide(color: t.border))),
          padding: EdgeInsets.only(
            top: MediaQuery.paddingOf(context).top,
            left: MediaQuery.paddingOf(context).left,
            right: MediaQuery.paddingOf(context).right,
          ),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: NatiSize.maxContentWidth),
              child: Padding(
                padding: EdgeInsets.symmetric(horizontal: compact ? 16 : 24, vertical: size.height < 500 ? 10 : (compact ? 14 : 20)),
                child: Row(
                  children: [
                    // Long-press cycles through the six time-of-day backgrounds.
                    GestureDetector(onLongPress: onLogoLongPress, child: const AppLogo(size: 34)),
                    const SizedBox(width: NatiSize.space3),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Text('Der · Die · Das',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: TextStyle(
                                  fontSize: compact ? 22 : 28, fontWeight: FontWeight.w700, color: t.text, height: 1.15)),
                          const SizedBox(height: 2),
                          Text('German nouns: article, plural & translations',
                              maxLines: 1,
                              overflow: TextOverflow.ellipsis,
                              style: TextStyle(fontSize: compact ? 13 : 15, color: t.textMuted)),
                        ],
                      ),
                    ),
                    const SizedBox(width: NatiSize.space3),
                    _ThemeToggle(onPressed: onToggleTheme),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

class _ThemeToggle extends StatelessWidget {
  const _ThemeToggle({required this.onPressed});
  final VoidCallback onPressed;

  @override
  Widget build(BuildContext context) {
    final t = NatiTheme.of(context);
    return Tooltip(
      message: t.isDark ? 'Light mode' : 'Dark mode',
      child: Material(
        color: t.surface,
        shape: CircleBorder(side: BorderSide(color: t.border)),
        clipBehavior: Clip.antiAlias,
        child: InkWell(
          onTap: onPressed,
          child: SizedBox(
            width: 40,
            height: 40,
            child: AnimatedSwitcher(
              duration: const Duration(milliseconds: 250),
              transitionBuilder: (c, a) => RotationTransition(turns: a, child: FadeTransition(opacity: a, child: c)),
              child: Icon(
                t.isDark ? Icons.light_mode_outlined : Icons.dark_mode_outlined,
                key: ValueKey(t.isDark),
                size: 20,
                color: t.isDark ? t.primary : t.textMuted,
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// The app icon (liquid "D" with er / as / ie), shown in the header.
class AppLogo extends StatelessWidget {
  const AppLogo({super.key, this.size = 34});
  final double size;

  @override
  Widget build(BuildContext context) {
    final t = NatiTheme.of(context);
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(size * 0.24),
        border: Border.all(color: t.border),
      ),
      clipBehavior: Clip.antiAlias,
      child: Image.asset('assets/logo.png', width: size, height: size, fit: BoxFit.cover, filterQuality: FilterQuality.medium),
    );
  }
}
