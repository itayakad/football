import React from 'react';
import { Image, StyleSheet, View } from 'react-native';

import { pixelAssets } from './assets';
import { PlayerHead } from './PlayerHead';

interface Props {
  occupants: number;
}

// Matches the window cut-outs drawn in scripts/pixel/build_sprites.py (bus is 98x36).
const WINDOW_POSITIONS = [
  { left: '9.2%', top: '16.7%', width: '10.2%', height: '36.1%' },
  { left: '21.4%', top: '16.7%', width: '10.2%', height: '36.1%' },
  { left: '33.7%', top: '16.7%', width: '10.2%', height: '36.1%' },
  { left: '45.9%', top: '16.7%', width: '10.2%', height: '36.1%' },
  { left: '58.2%', top: '16.7%', width: '10.2%', height: '36.1%' },
  { left: '70.4%', top: '16.7%', width: '7.1%', height: '36.1%' },
] as const;

export const TeamBus: React.FC<Props> = ({ occupants }) => (
  <View style={styles.frame}>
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
  </View>
);

const styles = StyleSheet.create({
  frame: {
    width: '100%',
    aspectRatio: 98 / 36,
    alignSelf: 'center',
    position: 'relative',
    overflow: 'hidden',
  },
  bus: {
    ...StyleSheet.absoluteFillObject,
    width: '100%',
    height: '100%',
  },
});
