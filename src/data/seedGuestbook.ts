import type { GuestbookEntry } from '../types/exhibition'

// 策展票根单独保管，浏览器只写入访客自己的留言。
export const seedGuestbook: GuestbookEntry[] = [
  {
    id: 'seed-8', ticketNo: 'SG-0008', createdAt: '2025-03-01T10:00:00+08:00',
    nickname: '台阶上的星星', firstSong: '小情歌 (二十年一刻 Live)', albumId: 'live-chronicles',
    message: '散场以后，整条街的人还在轻轻唱。回到家才发现，我竟然一路没有戴上耳机。',
  },
  {
    id: 'seed-7', ticketNo: 'SG-0007', createdAt: '2021-09-18T10:00:00+08:00',
    nickname: '池边散步', firstSong: '终点起点', albumId: 'pond-fables',
    message: '隔了好多年，在唱片行认出六个人的声音。这次把唱片带回家，和女儿从头听了一遍。',
  },
  {
    id: 'seed-6', ticketNo: 'SG-0006', createdAt: '2015-12-23T10:00:00+08:00',
    nickname: '木管少年', firstSong: '未了', albumId: 'winter-endless',
    message: '练琴练到想放弃的晚上，总会把这首歌听到最后。明天，再从第一页开始吧。',
  },
  {
    id: 'seed-5', ticketNo: 'SG-0005', createdAt: '2013-10-04T10:00:00+08:00',
    nickname: '北方的信', firstSong: '我好想你', albumId: 'autumn-story',
    message: '北京的第一场秋雨。下车前给很久没联系的朋友发了消息，等红灯的时候收到了回复。',
  },
  {
    id: 'seed-4', ticketNo: 'SG-0004', createdAt: '2011-11-30T10:00:00+08:00',
    nickname: '一粒橙子', firstSong: '你被写在我的歌里', albumId: 'what-is-troubling-you',
    message: '毕业那年，我们在宿舍分好了合唱的声部。如今听到前奏，我还是会等你先开口。',
  },
  {
    id: 'seed-3', ticketNo: 'SG-0003', createdAt: '2009-06-21T10:00:00+08:00',
    nickname: '阿禾', firstSong: '日光', albumId: 'spring-daylight',
    message: '第一次一个人坐火车去台东。车窗里忽然铺开的稻田，和耳机里的鼓点刚刚好。',
  },
  {
    id: 'seed-2', ticketNo: 'SG-0002', createdAt: '2006-10-28T10:00:00+08:00',
    nickname: '半只耳机', firstSong: '小情歌', albumId: 'little-universe',
    message: '同桌把左边的耳机递给我。那天下午的自习课，草稿纸上只留下了一个歌名。',
  },
  {
    id: 'seed-1', ticketNo: 'SG-0001', createdAt: '2005-09-24T10:00:00+08:00',
    nickname: '海盐', firstSong: '飞鱼', albumId: 'sodagreen-self-titled',
    message: '在校园电台听见这把声音，跑去广播室问了乐团的名字。那张写着三个字的纸条还夹在词典里。',
  },
].map(entry => ({ ...entry, isSeed: true }))
