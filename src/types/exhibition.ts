export type HallType = 'prelude' | 'vivaldi' | 'special';
export type SeasonType = 'spring' | 'summer' | 'autumn' | 'winter';
export type ParticlePreset = 'pollen' | 'heat' | 'leaves' | 'snow' | 'rain' | 'firefly';
export type TextureType = 'paper' | 'grain' | 'glass' | 'clean';
export type ReissueLabel = '鱼版' | '苏打绿版';
export type MoodTag = '治愈' | '雨夜' | '勇气' | '告别' | '狂热' | '日常';

export interface AlbumTheme {
  bg: string;
  bgGradient: string;
  surface: string;
  textPrimary: string;
  textMuted: string;
  accent: string;
  borderSubtle: string;
  texture: TextureType;
  particle: ParticlePreset;
  isDark: boolean;
}

export interface ListenLinks {
  netease?: string;
  qq?: string;
  spotify?: string;
  apple?: string;
  youtube?: string;
}

export interface TrackItem {
  number: number;
  disc?: 1 | 2;
  title: string;
  subtitle?: string;          // 如过场口白标记、现场篇章名（"二十年一刻 Live"）等
  durationSec?: number;       // 曲目参考时长（秒）
  isInstrumental?: boolean;   // 纯音乐或环境口白过场标记
  itunesTrackId?: number;     // 原版精确 iTunes trackId（优先直连试听流）
  reissueItunesTrackId?: number; // 复刻版对应精确 iTunes trackId
  itunesCollectionId?: number;   // 跨专辑合辑（如 live-chronicles）单曲所属专辑 ID
  localPath?: string;         // 可选静态本地音频路径，如 "/audio/little-universe/03.mp3"
  lyricQuote?: string;        // 简短代表性金句（进入歌词标本馆）
  moodTags?: MoodTag[];
  curatorNote?: string;       // 策展导聆注脚
  listenLinks?: ListenLinks;
}

export interface ReissueInfo {
  label: ReissueLabel;
  reissueTitle: string;       // 如 "《不同名专辑》（同名专辑复刻版）" 或 "《春·日光（苏打绿版）》"
  reissueYear: string;        // 如 "2022" / "2023" / "2024" / "2025"
  period: string;             // 如 "复刻计划 · 鱼丁糸首发 / 苏打绿版"
  itunesCollectionId: number; // 复刻版双 CD 官方 iTunes Collection ID
  summary: string;            // 原版与复刻版的编曲、夺回团名历程与时代意义对比说明
  bonusDiscTitle: string;     // CD2 展柜标题，如 "Disc 2 · 梦幻重录与早期单曲特典" / "Disc 2 · In Summer 印夏天精选"
  bonusHighlights: string[];  // 策展亮点摘要
  bonusTracks: TrackItem[];   // CD2 代表特典曲目列表（可见且支持直接点击播放！）
}

export interface AlbumEntry {
  id: string;
  curationOrder: number;      // 展厅翻页顺序 1..12（保证韦瓦第四季连贯）
  chronologicalOrder: number; // 时空轴编年顺序 1..12（2005..2025）
  hall: HallType;
  season?: SeasonType;
  artistDisplay?: string;     // 默认 "苏打绿 Sodagreen"，《池堂怪谈》为 "鱼丁糸 Oaeen"
  title: string;
  enTitle: string;
  originalYear: string;
  releaseDate: string;        // 如 "2006.10"
  city?: string;              // 韦瓦第四季对应 台东 / 伦敦 / 北京 / 柏林
  itunesCollectionId: number; // 原版官方 iTunes Collection ID
  tagline: string;            // 一句话策展导语
  curatorEssay: string;       // 专辑策展短文（120–220 字）
  theme: AlbumTheme;
  coverArt: {
    palette: [string, string, string];
    reissuePalette?: [string, string, string]; // 切换复刻态时的微调封套色彩
    motif: 'circle' | 'rings' | 'waves' | 'lines' | 'grid' | 'prism';
    monogram: string;         // 封面中心印记字符，如 "春" / "夏" / "秋" / "冬" / "05"
    reissueMonogram?: string; // 复刻态印记，如 "鱼" / "廿"
  };
  tracks: TrackItem[];        // 100% 完整原版曲目表
  reissue?: ReissueInfo;
}

export interface GuestbookEntry {
  id: string;
  ticketNo: string;           // 如 "SG-0001"
  nickname: string;
  firstSong: string;          // 入坑曲目（支持匹配曲库一键点播）
  albumId: string;            // 关联专辑配色与展厅跳转
  message: string;
  createdAt: string;
  isSeed?: boolean;           // 内置策展票根标记（用户仅可撤回本人新增票根）
}
export type Edition = 'original' | 'reissue'
