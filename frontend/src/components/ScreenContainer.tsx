import React from 'react';
import { Image, StyleSheet, View, ViewStyle, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { colors, spacing } from '../theme';
import { pixelAssets } from './pixel/assets';

export type Backdrop = 'default' | 'bus';

const BACKDROPS = {
  default: { source: pixelAssets.screenTile, dim: 0, mode: 'repeat' },
  // Team screen: the squad sits inside the team bus.
  bus: { source: pixelAssets.busInterior, dim: 0.35, mode: 'cover' },
} as const;

interface Props {
  children:    React.ReactNode;
  scroll?:     boolean;
  style?:      ViewStyle;
  contentStyle?: ViewStyle;
  backdrop?:   Backdrop;
}

// Standard screen wrapper. Handles safe-area + dark background + horizontal padding.
// Pass scroll={false} for screens that need fixed layout (e.g. live feed).
export const ScreenContainer: React.FC<Props> = ({ children, scroll = true, style, contentStyle, backdrop = 'default' }) => {
  return (
    <SafeAreaView style={[styles.safe, style]} edges={['top', 'bottom']}>
      <Image
        source={BACKDROPS[backdrop].source}
        resizeMode={BACKDROPS[backdrop].mode}
        style={[StyleSheet.absoluteFillObject, styles.backdrop]}
      />
      {BACKDROPS[backdrop].dim > 0 && (
        <View style={[StyleSheet.absoluteFillObject, { backgroundColor: `rgba(6,10,22,${BACKDROPS[backdrop].dim})` }]} />
      )}
      {scroll ? (
        <ScrollView
          contentContainerStyle={[styles.content, contentStyle]}
          showsVerticalScrollIndicator={false}
        >
          {children}
        </ScrollView>
      ) : (
        <View style={[styles.fixed, contentStyle]}>{children}</View>
      )}
    </SafeAreaView>
  );
};

const styles = StyleSheet.create({
  safe: {
    flex: 1,
    backgroundColor: colors.bg.base,
  },
  backdrop: { width: '100%', height: '100%' },
  content: {
    paddingHorizontal: spacing.lg,
    paddingTop:        spacing.lg,
    paddingBottom:     spacing.xxl,
    gap:               spacing.lg,
  },
  fixed: {
    flex: 1,
    paddingHorizontal: spacing.lg,
  },
});
