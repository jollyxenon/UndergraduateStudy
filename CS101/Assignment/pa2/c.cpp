#include <bits/stdc++.h>

using namespace std;

const long long INF = LLONG_MAX / 2;

struct Gate {
  long long h, c;

  // c >= 0 在 c < 0 前
  // c >= 0 时，h 升序排
  // c < 0 时，h + c 降序排
  bool operator<(const Gate &other) const {
    bool pos_a = (c >= 0);
    bool pos_b = (other.c >= 0);
    if (pos_a != pos_b) {
      return pos_a > pos_b;
    }
    if (pos_a) {
      return h < other.h;
    }
    return (h + c) > (other.h + other.c);
  }
};

long long calc_min_energy(const vector<Gate> &gates) {
  long long cur_c = 0;
  long long min_x = -INF;
  for (const auto &g : gates) {
    min_x = max(min_x, g.h - cur_c);
    cur_c += g.c;
  }
  return min_x;
}

int main() {
  int n;

  cin >> n;

  vector<long long> init_h(n);
  for (int i = 0; i < n; i++) {
    cin >> init_h[i];
  }

  vector<Gate> gates;
  gates.reserve(n + 1001);

  for (int i = 0; i < n; i++) {
    long long a, b;
    cin >> a >> b;
    gates.push_back({init_h[i], b - a});
  }

  sort(gates.begin(), gates.end());
  cout << calc_min_energy(gates) << '\n';

  int q;
  cin >> q;
  for (int k = 0; k < q; k++) {
    long long h, a, b;
    cin >> h >> a >> b;
    Gate new_gate = {h, b - a};

    auto pos = lower_bound(gates.begin(), gates.end(), new_gate);
    gates.insert(pos, new_gate);

    cout << calc_min_energy(gates) << '\n';
  }

  return 0;
}