#include <bits/stdc++.h>

using namespace std;

int a[15];
int vis[15];
int totalCnt[34];
set<int> waitSet;

int tileToId(const string &s) {
  int num = s[0] - '1';
  if (s[1] == 'm')
    return num;
  if (s[1] == 'p')
    return 9 + num;
  if (s[1] == 's')
    return 18 + num;
  return 27 + num;
}

// 判断 5 张牌是否可以组成雀头 + 面子
bool canFormPairAndMeld(vector<int> five) {
  sort(five.begin(), five.end());

  // 枚举雀头
  for (int p = 0; p < 4; ++p) {
    if (five[p] == five[p + 1]) {
      vector<int> rem3;
      for (int idx = 0; idx < 5; ++idx) {
        if (idx != p && idx != p + 1) {
          rem3.push_back(five[idx]);
        }
      }

      // 判定刻子
      if (rem3[0] == rem3[1] && rem3[1] == rem3[2]) {
        return true;
      }

      // 判定顺子
      if (rem3[0] < 27 && (rem3[0] % 9) <= 6) {
        if (rem3[1] == rem3[0] + 1 && rem3[2] == rem3[0] + 2) {
          return true;
        }
      }
    }
  }
  return false;
}

// 提取 3 组面子
void dfs(int cnt) {
  if (cnt == 3) {
    vector<int> rem4;
    for (int i = 1; i <= 13; ++i) {
      if (vis[i] == 0) {
        rem4.push_back(a[i]);
      }
    }

    // 枚举第 14 张牌
    for (int tile = 0; tile < 34; ++tile) {
      if (totalCnt[tile] == 4)
        continue;
      if (waitSet.count(tile))
        continue;

      vector<int> five = rem4;
      five.push_back(tile);
      if (canFormPairAndMeld(five)) {
        waitSet.insert(tile);
      }
    }
    return;
  }

  // 寻找以 a[i] 为首的刻子或顺子
  for (int i = 1; i <= 13; ++i) {
    if (vis[i] != 0)
      continue;

    // 若当前牌与前一张未使用的牌点数完全相同，剪枝
    if (i > 1 && a[i] == a[i - 1] && vis[i - 1] == 0)
      continue;

    // 在 i 之后找两张未使用的相同牌尝试组成刻子
    int j = -1, k = -1;
    for (int idx = i + 1; idx <= 13; ++idx) {
      if (vis[idx] == 0 && a[idx] == a[i]) {
        if (j == -1)
          j = idx;
        else if (k == -1) {
          k = idx;
          break;
        }
      }
    }
    if (j != -1 && k != -1) {
      vis[i] = vis[j] = vis[k] = cnt + 1;
      dfs(cnt + 1);
      vis[i] = vis[j] = vis[k] = 0;
    }

    // 尝试组成顺子
    if (a[i] < 27 && (a[i] % 9) <= 6) {
      int p1 = -1, p2 = -1;
      for (int idx = i + 1; idx <= 13; ++idx) {
        if (vis[idx] != 0)
          continue;
        if (p1 == -1 && a[idx] == a[i] + 1) {
          p1 = idx;
        } else if (p1 != -1 && p2 == -1 && a[idx] == a[i] + 2) {
          p2 = idx;
          break;
        }
      }
      if (p1 != -1 && p2 != -1) {
        vis[i] = vis[p1] = vis[p2] = cnt + 1;
        dfs(cnt + 1);
        vis[i] = vis[p1] = vis[p2] = 0;
      }
    }
  }
}

void solve() {
  fill(vis, vis + 15, 0);
  fill(totalCnt, totalCnt + 34, 0);
  waitSet.clear();

  for (int i = 1; i <= 13; ++i) {
    string s;
    cin >> s;
    a[i] = tileToId(s);
    totalCnt[a[i]]++;
  }

  sort(a + 1, a + 14);
  dfs(0);

  cout << waitSet.size() << "\n";
}

int main() {
  int T;

  cin >> T;

  for (int i = 0; i < T; ++i) {
    solve();
  }

  return 0;
}