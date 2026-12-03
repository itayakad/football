import React from 'react';
import {
  ActivityIndicator,
  Image,
  ImageSourcePropType,
  Pressable,
  StyleSheet,
  Text,
  useWindowDimensions,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useQuery } from '@tanstack/react-query';
import { NavigationProp, useNavigation } from '@react-navigation/native';

import { api } from '../api/client';
import { RosterResponse } from '../api/types';
import { OpponentPanel } from '../components/pixel/OpponentPanel';
import { PixelImageFrame } from '../components/pixel/PixelImageFrame';
import { TeamBus } from '../components/pixel/TeamBus';
import { pixelAssets } from '../components/pixel/assets';
import { useUserTeamId } from '../state/userTeam';
import { RootStackParamList } from '../navigation/types';
import { pixelTypography } from '../theme';

export const HomeScreen: React.FC = () => {
  const userTeamId = useUserTeamId();
  const navigation = useNavigation<NavigationProp<RootStackParamList>>();
  const { width: screenWidth, height: screenHeight } = useWindowDimensions();
  const contentWidth = Math.max(0, screenWidth - 24);
  const logoSize = fitImage(contentWidth * 0.78, 60 / 21, 500, 161);
  const panelSize = fitImage(contentWidth * 0.86, 126 / 40, 548, 174);
  const busSize = fitImage(contentWidth * 0.86, 102 / 40, 548, 194);
  // Slide the background so its road sits under the bus's wheels, wherever the layout puts the bus.
  const busRef = React.useRef<View>(null);
  const [wheelY, setWheelY] = React.useState<number | null>(null);
  const measureBus = React.useCallback(() => {
    busRef.current?.measureInWindow((_x, y, _w, h) => setWheelY(y + h * BUS_WHEEL_BOTTOM));
  }, []);
  const backgroundShift = wheelY === null
    ? BG_DEFAULT_SHIFT * screenHeight
    : shiftRoadTo(wheelY, screenWidth, screenHeight);
  const backgroundTransform = { transform: [{ scale: BG_SCALE }, { translateY: backgroundShift }] };
  const landmarkBase = artToScreenY(LANDMARK_BASE_FRACTION, backgroundShift, screenWidth, screenHeight);
  const trophyBase = artToScreenY(TROPHY_BASE_FRACTION, backgroundShift, screenWidth, screenHeight);
  // Landmark sprites carry HILL_SKIRT px of grass below their hills; size by the
  // visible part and let the skirt hang below, behind the skyline.
  // Sprite widths include HILL_SHIFT px added on the right (see build_sprites.py on_hill).
  const stadiumSize = withSkirt(fitImage(screenWidth * 0.55 * (76 / 72), 76 / 40, 330 * (76 / 72), 198), 76);
  // The trophy sprite is 40 art px plus 16 px of hill stretching right, behind the stadium.
  const trophySize = withSkirt(fitImage(screenWidth * 0.4 * (60 / 40), 60 / 35, 220 * (60 / 40), 190), 60);

  const { data: dashboard, isLoading, error, refetch } = useQuery({
    queryKey: ['dashboard', userTeamId],
    queryFn: () => api.dashboard(userTeamId!),
    enabled: !!userTeamId,
  });
  const { data: roster } = useQuery({
    queryKey: ['roster', userTeamId],
    queryFn: () => api.roster(userTeamId!),
    enabled: !!userTeamId,
  });

  React.useEffect(() => navigation.addListener('focus', () => refetch()), [navigation, refetch]);

  const occupantCount = occupantCountFor(roster);

  return (
    <View style={styles.root}>
      <Image source={pixelAssets.backgroundSky} resizeMode="cover" style={[styles.backgroundImage, backgroundTransform]} />
      {/* Landmarks stand between the sky and the skyline, so their bases hide behind the trees. */}
      <Landmark
        label="League"
        source={pixelAssets.landmarkTrophy}
        size={trophySize}
        style={{ left: screenWidth * 0.08 - HILL_SHIFT * (trophySize.width / 60), top: trophyBase - trophySize.visibleHeight }}
        onPress={() => navigation.navigate('League')}
      />
      <Landmark
        label="Stadium"
        source={pixelAssets.landmarkStadium}
        size={stadiumSize}
        style={{ right: screenWidth * 0.04, top: landmarkBase - stadiumSize.visibleHeight }}
        onPress={() => navigation.navigate('Stadium')}
      />
      {/* Covers the landmarks' bases but must not swallow their taps. */}
      <View pointerEvents="none" style={StyleSheet.absoluteFill}>
        <Image source={pixelAssets.backgroundFront} resizeMode="cover" style={[styles.backgroundImage, backgroundTransform]} />
      </View>
      <SafeAreaView pointerEvents="box-none" style={styles.safe} edges={['top', 'bottom']}>
        <View pointerEvents="box-none" style={styles.content}>
          <View pointerEvents="box-none" style={styles.topBar}>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Friends"
              onPress={() => navigation.navigate('Friends')}
              style={({ pressed }) => [styles.cornerButton, pressed && styles.pressed]}
            >
              <Image source={pixelAssets.friendsButton} resizeMode="contain" style={styles.cornerImage} />
            </Pressable>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel="Settings"
              onPress={() => navigation.navigate('Settings')}
              style={({ pressed }) => [styles.cornerButton, pressed && styles.pressed]}
            >
              <Image source={pixelAssets.settingsButton} resizeMode="contain" style={styles.cornerImage} />
            </Pressable>
          </View>

          <View pointerEvents="box-none" style={styles.topGroup}>
          <PixelImageFrame
            source={pixelAssets.gameLogo}
            aspectRatio={60 / 21}
            style={[styles.gameLogo, logoSize]}
          />

          {dashboard && (
            <TeamLeagueRow teamName={dashboard.team.name} leagueName={dashboard.team.leagueName} />
          )}
          </View>

          {/* Open sky: the League trophy and the Stadium show through here. */}
          <View pointerEvents="none" style={styles.spacer} />

          <View ref={busRef} onLayout={measureBus} style={[styles.busWrap, busSize]}>
            <TeamBus occupants={occupantCount} onPress={() => navigation.navigate('Team')} />
          </View>

          {/* Next opponent sits on the grass below the road. */}
          <View style={styles.bottomGroup}>
            {dashboard ? (
              <View style={[styles.panelWrap, panelSize]}>
                {dashboard.nextMatch ? (
                  <OpponentPanel
                    week={dashboard.nextMatch.week}
                    totalWeeks={dashboard.nextMatch.totalWeeks}
                    opponentName={dashboard.nextMatch.opponent.name}
                    identity={dashboard.nextMatch.opponent.identity}
                    onPress={() => navigation.navigate('MatchPreview', { matchId: dashboard.nextMatch!.id })}
                  />
                ) : (
                  <View style={styles.emptyPanel}>
                    <Text style={pixelTypography.body}>SEASON COMPLETE</Text>
                  </View>
                )}
              </View>
            ) : isLoading || !userTeamId ? (
              <ActivityIndicator color="#DCEBFF" style={styles.loader} />
            ) : (
              <View style={styles.emptyPanel}>
                <Text style={pixelTypography.caption}>
                  {error ? 'FAILED TO LOAD DASHBOARD' : 'NO DASHBOARD DATA'}
                </Text>
              </View>
            )}
          </View>
        </View>
      </SafeAreaView>
    </View>
  );
};

function Landmark({ label, source, size, style, onPress }: {
  label: string;
  source: ImageSourcePropType;
  size: { width: number; height: number; visibleHeight?: number };
  style: object;
  onPress: () => void;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      onPress={onPress}
      style={({ pressed }) => [styles.landmark, { width: size.width, height: size.height }, style, pressed && styles.landmarkPressed]}
    >
      <Image source={source} resizeMode="stretch" style={styles.landmarkImage} />
    </Pressable>
  );
}

function TeamLeagueRow({ teamName, leagueName }: { teamName: string; leagueName: string }) {
  return (
    <View style={styles.teamLeagueRow}>
      <Image source={pixelAssets.helmet} resizeMode="contain" style={styles.teamMark} />
      <Text numberOfLines={1} adjustsFontSizeToFit style={styles.teamName}>{teamName}</Text>
      <View style={styles.divider} />
      <Image source={pixelAssets.league} resizeMode="contain" style={styles.leagueMark} />
      <Text numberOfLines={1} adjustsFontSizeToFit style={styles.leagueName}>{leagueName}</Text>
    </View>
  );
}

function occupantCountFor(roster?: RosterResponse) {
  if (!roster) return 6;
  const playerCount = roster.groups.reduce((count, group) => count + group.players.length, 0);
  const coachCount = roster.team.coaches.length;
  return Math.max(1, Math.min(6, playerCount + coachCount));
}

// Background art (192x128, see build_sprites.py) and how HomeScreen draws it.
const BG_ASPECT = 192 / 128;
const BG_SCALE = 1.35;
const BG_DEFAULT_SHIFT = -0.12;    // translateY as a fraction of screen height
const ROAD_FRACTION = 92 / 128;    // wheels ride the road's centre line (road spans rows 90-95)
const BUS_WHEEL_BOTTOM = 37 / 40;  // where the wheels touch down in the bus art

const LANDMARK_BASE_FRACTION = 76 / 128;  // partway down the skyline, so buildings hide the hill's foot
// The skyline is taller on the left, so the trophy's hill sits higher to stay visible.
const TROPHY_BASE_FRACTION = 72 / 128;

/** Screen y of a row of the background art (fraction of its height) under the current transform. */
function artToScreenY(fraction: number, shift: number, width: number, height: number) {
  const drawnHeight = Math.max(height, width / BG_ASPECT);
  const top = (height - drawnHeight) / 2;
  return height / 2 + (top + fraction * drawnHeight - height / 2 + shift) * BG_SCALE;
}

/**
 * translateY that puts the background's road at screen y `target`, given
 * resizeMode="cover" plus [scale, translateY] (RN scales the translate too).
 * Clamped so the scaled image still covers the whole screen.
 */
function shiftRoadTo(target: number, width: number, height: number) {
  const drawnHeight = Math.max(height, width / BG_ASPECT);
  const top = (height - drawnHeight) / 2;
  const roadImageY = top + ROAD_FRACTION * drawnHeight;
  const shift = (target - height / 2) / BG_SCALE - roadImageY + height / 2;
  // keep the scaled image's top <= 0 and bottom >= height
  const maxShift = height / 2 - (height / 2) / BG_SCALE - top;
  const minShift = height / 2 + (height / 2) / BG_SCALE - (top + drawnHeight);
  return Math.min(maxShift, Math.max(minShift, shift));
}

const HILL_SKIRT = 16; // must match HILL_SKIRT in scripts/pixel/build_sprites.py
const HILL_SHIFT = 4;  // must match HILL_SHIFT there; keeps left-anchored landmarks in place

/** Grow a landmark's box by the hill skirt (in art px, scaled by the sprite's art width). */
function withSkirt(size: { width: number; height: number }, artWidth: number) {
  const skirt = HILL_SKIRT * (size.width / artWidth);
  return { width: size.width, height: size.height + skirt, visibleHeight: size.height };
}

function fitImage(preferredWidth: number, aspectRatio: number, maxWidth: number, maxHeight: number) {
  const width = Math.min(preferredWidth, maxWidth, maxHeight * aspectRatio);
  return { width, height: width / aspectRatio };
}

const styles = StyleSheet.create({
  root: { flex: 1, backgroundColor: '#2E8617' },
  backgroundImage: {
    ...StyleSheet.absoluteFillObject,
    width: '100%',
    height: '100%',
  },
  safe: { flex: 1, backgroundColor: 'transparent' },
  content: {
    flex: 1,
    paddingHorizontal: 12,
    paddingTop: 4,
    paddingBottom: 12,
  },
  topGroup: { gap: 8 },
  spacer: { flex: 1, minHeight: 24 },
  landmark: { position: 'absolute' },
  landmarkPressed: { transform: [{ translateY: 2 }], opacity: 0.9 },
  landmarkImage: { width: '100%', height: '100%' },
  topBar: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  cornerButton: {
    width: 38,
    height: 38,
    alignItems: 'center',
    justifyContent: 'center',
  },
  cornerImage: { width: 32, height: 32 },
  pressed: { opacity: 0.72 },
  gameLogo: { alignSelf: 'center' },
  teamLeagueRow: {
    height: 34,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    paddingHorizontal: 4,
  },
  teamMark: { width: 42, height: 35 },
  leagueMark: { width: 38, height: 35 },
  teamName: { ...pixelTypography.caption, color: '#B6C7E3', fontSize: 8, maxWidth: '30%' },
  leagueName: { ...pixelTypography.caption, color: '#B6C7E3', fontSize: 8, maxWidth: '34%' },
  divider: { width: 2, height: 28, backgroundColor: 'rgba(129, 190, 247, .36)', marginHorizontal: 5 },
  panelWrap: { alignSelf: 'center' },
  busWrap: { alignSelf: 'center' },
  // Gap below the road so the panel stands on grass, not tarmac.
  bottomGroup: { marginTop: 56, marginBottom: 18 },
  emptyPanel: {
    minHeight: 112,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 2,
    borderColor: '#0B1F38',
    backgroundColor: 'rgba(5, 34, 70, .82)',
  },
  loader: { minHeight: 112 },
});
