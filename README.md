# Pinderland podcast feed

Apple-ready RSS feed for **Pinderland**, Jimmy's daily podcast:
好玩的心理學、發展心理學的新發現、每日新聞、科技。歡迎來我的世界，Pin it。

- Feed: https://ss114295873-rgb.github.io/pinderland-podcast/feed.xml
- Episodes are produced and hosted by Muse; `transform_feed.py` mirrors that
  feed and adds the channel metadata Apple Podcasts requires
  (author `Pinderland`, primary category `Education`, language `zh-Hant`).
- A scheduled GitHub Actions workflow refreshes `feed.xml` and `cover.jpg`
  several times a day, so new daily episodes appear automatically.
