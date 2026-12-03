import React from 'react';
import { Image, Pressable, StyleSheet } from 'react-native';

import { pixelAssets } from './assets';
import { PlayerHead } from './PlayerHead';

interface Props {
  occupants: number;
  onPress?: () => void;
}

// Matches the window cut-outs drawn in scripts/pixel/build_sprites.py (bus is 102x40).
const WINDOW_POSITIONS = [
  { left: '10.8%', top: '20.0%', width: '9.8%', height: '32.5%' },
  { left: '22.5%', top: '20.0%', width: '9.8%', height: '32.5%' },
  { left: '34.3%', top: '20.0%', width: '9.8%', height: '32.5%' },
  { left: '46.1%', top: '20.0%', width: '9.8%', height: '32.5%' },
  { left: '57.8%', top: '20.0%', width: '9.8%', height: '32.5%' },
  { left: '69.6%', top: '20.0%', width: '6.9%', height: '32.5%' },
] as const;

export const TeamBus: React.FC<Props> = ({ occupants, onPress }) => (
  <Pressable
    accessibilityRole="button"
    accessibilityLabel="Team"
    onPress={onPress}
    style={({ pressed }) => [styles.frame, pressed && styles.pressed]}
  >
    <Image source={pixelAssets.bus} resizeMode="stretch" style={styles.bus} />
    {/* TODO: replace these generic heads with the team's top-player portraits once
        the home-game presentation is established and portrait art is available. */}
    {WINDOW_POSITIONS.slice(0, Math.max(0, Math.min(occupants, WINDOW_POSITIONS.length))).map((position, index) => (
      <PlayerHead
        key={index}
        source={pixelAssets.playerHeads[index % pixelAssets.playerHeads.length]}
        style={position}
      />
    ))}
  </Pressable>
);

const styles = StyleSheet.create({
  frame: {
    width: '100%',
    aspectRatio: 102 / 40,
    alignSelf: 'center',
    position: 'relative',
    overflow: 'hidden',
  },
  pressed: { transform: [{ translateY: 2 }], opacity: 0.9 },
  bus: {
    ...StyleSheet.absoluteFillObject,
    width: '100%',
    height: '100%',
  },
});
