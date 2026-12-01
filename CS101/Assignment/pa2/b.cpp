#include <algorithm>
#include <cstdio>

// The struct for nodes in AVL.
struct Node {
  int size;
  int val;
  int height;
  long long depth_sum;
  long long sub_dist_sum;
  Node *parent, *child[2];
  ~Node();
} dummy{0, 0, 0, 0, 0, nullptr, {nullptr, nullptr}};

// We can handle fewer boundary conditions if we implement AVL with a dummy
// node.
Node *dummyptr = &dummy;

// Node destructor.
Node::~Node() {
  if (this == dummyptr)
    return;
  if (child[0] != dummyptr)
    delete child[0];
  if (child[1] != dummyptr)
    delete child[1];
}

// The struct for an AVL tree.
struct Tree {
  Node *root;
  ~Tree() {
    if (root != dummyptr)
      delete root;
  }
} tree{dummyptr};

void update(Node *u) {
  if (u == dummyptr) {
    return;
  }

  Node *left_child = u->child[0];
  Node *right_child = u->child[1];

  long long left_size = left_child->size;
  long long right_size = right_child->size;

  // 更新子树大小与高度
  u->size = 1 + left_child->size + right_child->size;
  u->height = 1 + std::max(left_child->height, right_child->height);

  // 左子树所有节点到 u 的距离总和、右子树所有节点到 u 的距离总和
  long long left_to_u = left_child->depth_sum + left_size;
  long long right_to_u = right_child->depth_sum + right_size;

  u->depth_sum = left_to_u + right_to_u;

  // 子树内部两两距离和 = 左子树内部 + 右子树内部 + 跨越 u 的所有点对距离和
  u->sub_dist_sum = left_child->sub_dist_sum + right_child->sub_dist_sum +
                    left_to_u * (1 + right_size) + right_to_u * (1 + left_size);
}

// Perform a single rotation on node u.
void rotate(Node *u) {
  if (u == dummyptr || u->parent == dummyptr) {
    return;
  }

  Node *p = u->parent; // u 的父节点
  Node *g = p->parent; // u 的祖父节点

  // 将 u 连接到祖父节点 g 下方
  u->parent = g;
  if (g == dummyptr) {
    tree.root = u;
  } else {
    if (g->child[0] == p) {
      g->child[0] = u;
    } else {
      g->child[1] = u;
    }
  }

  // 根据 u 是 p 的左孩子还是右孩子，调整父子关系与中间子树
  if (p->child[0] == u) {
    // u 是 p 的左孩子，执行右旋
    Node *middle_subtree = u->child[1];
    p->child[0] = middle_subtree;
    if (middle_subtree != dummyptr) {
      middle_subtree->parent = p;
    }
    u->child[1] = p;
    p->parent = u;
  } else {
    // u 是 p 的右孩子，执行左旋
    Node *middle_subtree = u->child[0];
    p->child[1] = middle_subtree;
    if (middle_subtree != dummyptr) {
      middle_subtree->parent = p;
    }
    u->child[0] = p;
    p->parent = u;
  }

  // 先更新位置变低的 p，再更新位置变高的 u
  update(p);
  update(u);
}

// Check and correct imbalances from u to root.
// If an imbalance is Case 1 (LL or RR), Perform the single rotation once.
// If an imbalance is Case 2 (LR or RL), Perform the single rotation twice.
// If an imbalance is Case 3 (L- or R-), Perform the single rotation once.
void update_and_balance(Node *u) {
  Node *cur = u;
  while (cur != dummyptr) {
    update(cur);

    int left_height = cur->child[0]->height;
    int right_height = cur->child[1]->height;
    int balance_factor = left_height - right_height;

    if (balance_factor == 2) {
      // 左子树过高
      Node *left_child = cur->child[0];
      if (left_child->child[0]->height >= left_child->child[1]->height) {
        // Case 1 (LL) 或 Case 3 (L-)：单旋一次
        rotate(left_child);
        cur = left_child;
      } else {
        // Case 2 (LR)：对左孩子的右孩子连续单旋两次
        Node *lr_child = left_child->child[1];
        rotate(lr_child);
        rotate(lr_child);
        cur = lr_child;
      }
    } else if (balance_factor == -2) {
      // 右子树过高
      Node *right_child = cur->child[1];
      if (right_child->child[1]->height >= right_child->child[0]->height) {
        // Case 1 (RR) 或 Case 3 (R-)：单旋一次
        rotate(right_child);
        cur = right_child;
      } else {
        // Case 2 (RL)：对右孩子的左孩子连续单旋两次
        Node *rl_child = right_child->child[0];
        rotate(rl_child);
        rotate(rl_child);
        cur = rl_child;
      }
    }

    cur = cur->parent;
  }
}

// Subtask 1: Insert x into the AVL, and maintain the balance.
// Insertion is stable. In other words, the last inserted node should be the
// last node in in-order traversal among those who have the same value.
void insert(int x) {
  Node *new_node = new Node;
  new_node->size = 1;
  new_node->val = x;
  new_node->height = 1;
  new_node->depth_sum = 0;
  new_node->sub_dist_sum = 0;
  new_node->parent = dummyptr;
  new_node->child[0] = dummyptr;
  new_node->child[1] = dummyptr;

  if (tree.root == dummyptr) {
    tree.root = new_node;
    return;
  }

  Node *cur = tree.root;
  Node *parent_node = dummyptr;

  // 向下寻找插入位置
  while (cur != dummyptr) {
    parent_node = cur;
    if (x < cur->val) {
      cur = cur->child[0];
    } else {
      cur = cur->child[1];
    }
  }

  // 挂接到 parent_node 下方
  new_node->parent = parent_node;
  if (x < parent_node->val) {
    parent_node->child[0] = new_node;
  } else {
    parent_node->child[1] = new_node;
  }

  // 向上更新信息并恢复平衡
  update_and_balance(parent_node);
}

// Subtask 2: Find x in the AVL.
// If x not found, return dummyptr.
// If there are multiple nodes with node.val==x, return the node with the
// smallest depth.
Node *find(int x) {
  Node *cur = tree.root;
  while (cur != dummyptr) {
    if (x == cur->val) {
      return cur;
    } else if (x < cur->val) {
      cur = cur->child[0];
    } else {
      cur = cur->child[1];
    }
  }
  return dummyptr;
}

// Subtask 3: Erase x from the AVL, and maintain the balance.
// If x not found, just do nothing and return.
// If there are multiple nodes with node.val==x, erase the node with the
// smallest depth. If the erased node has two children, replace it with the
// first node of in-order traversal of its right subtree.
void erase(int x) {
  Node *target = find(x);
  if (target == dummyptr) {
    return;
  }

  // 确定实际要从树上摘除的物理节点 node_to_delete
  Node *node_to_delete = target;
  if (target->child[0] != dummyptr && target->child[1] != dummyptr) {
    // 若有两个孩子，寻找右子树中序遍历的第一个节点（右子树最小节点）
    Node *successor = target->child[1];
    while (successor->child[0] != dummyptr) {
      successor = successor->child[0];
    }
    target->val = successor->val;
    node_to_delete = successor;
  }

  // node_to_delete 最多只有一个孩子，取出该孩子（若无孩子则为 dummyptr）
  Node *child_node = dummyptr;
  if (node_to_delete->child[0] != dummyptr) {
    child_node = node_to_delete->child[0];
  } else {
    child_node = node_to_delete->child[1];
  }

  Node *parent_node = node_to_delete->parent;
  if (child_node != dummyptr) {
    child_node->parent = parent_node;
  }

  if (parent_node == dummyptr) {
    tree.root = child_node;
  } else {
    if (parent_node->child[0] == node_to_delete) {
      parent_node->child[0] = child_node;
    } else {
      parent_node->child[1] = child_node;
    }
  }

  // 释放内存前必须断开左右孩子指针，防止 ~Node() 误删子树
  node_to_delete->child[0] = dummyptr;
  node_to_delete->child[1] = dummyptr;
  delete node_to_delete;

  if (parent_node != dummyptr) {
    update_and_balance(parent_node);
  }
}

// Subtask 4: Query the k-th node in the AVL.
int kth(int k) {
  Node *cur = tree.root;
  int remaining = k;

  while (cur != dummyptr) {
    int left_size = cur->child[0]->size;
    if (remaining <= left_size) {
      cur = cur->child[0];
    } else if (remaining == left_size + 1) {
      return cur->val;
    } else {
      remaining = remaining - (left_size + 1);
      cur = cur->child[1];
    }
  }
  return 0;
}

// Subtask 5: Return the sum of pairwise distances among the k smallest nodes.
// Each unordered pair of distinct nodes is counted once.
// Distance is the number of edges on the path in the current AVL tree.
// Paths may pass through nodes outside the k smallest nodes.
// Return 0 when k == 1.
long long kthSmallPairDistanceSum(int k) {
  if (k <= 1) {
    return 0;
  }

  Node *cur = tree.root;
  int remaining = k;            // 还需要从 cur 子树中选出的节点个数
  long long selected_count = 0; // 此前已经选出的节点个数
  long long selected_dist_to_cur =
      0;             // 此前已选出的所有节点到当前节点 cur 的距离总和
  long long ans = 0; // 此前已选出节点内部的两两距离总和

  while (cur != dummyptr && remaining > 0) {
    Node *left_child = cur->child[0];
    int left_size = left_child->size;

    if (remaining <= left_size) {
      // 所需节点全部在左子树中，直接向左走一步
      // 此前已选出的每个节点到 left_child 的距离都比到 cur 多 1
      selected_dist_to_cur = selected_dist_to_cur + selected_count;
      cur = left_child;
    } else if (remaining == left_size + 1) {
      // 左子树全部节点加上 cur 自身刚好凑齐 k 个节点
      long long new_count = left_size + 1;
      long long new_dist_to_cur = left_child->depth_sum + left_size;
      long long new_internal_ans = left_child->sub_dist_sum + new_dist_to_cur;

      // 将新选入的集合与此前已选集合合并
      ans = ans + new_internal_ans + new_count * selected_dist_to_cur +
            selected_count * new_dist_to_cur;
      break;
    } else {
      // 左子树全部节点与 cur 自身都要选入，且还需去右子树继续选
      long long new_count = left_size + 1;
      long long new_dist_to_cur = left_child->depth_sum + left_size;
      long long new_internal_ans = left_child->sub_dist_sum + new_dist_to_cur;

      // 先在 cur 处合并距离贡献
      ans = ans + new_internal_ans + new_count * selected_dist_to_cur +
            selected_count * new_dist_to_cur;

      selected_count = selected_count + new_count;
      selected_dist_to_cur = selected_dist_to_cur + new_dist_to_cur;

      // 再向右走一步进入右子树，已选集合中所有节点到右孩子的距离均增加 1
      selected_dist_to_cur = selected_dist_to_cur + selected_count;
      remaining = remaining - (left_size + 1);
      cur = cur->child[1];
    }
  }

  return ans;
}

// Print the pre-order of AVL to check whether you maintain the tree structure
// correctly.
void preorder(Node *u) {
  if (u == dummyptr)
    return;
  printf("%d %d %d %d\n", u->val, u->parent->val, u->child[0]->val,
         u->child[1]->val);
  preorder(u->child[0]);
  preorder(u->child[1]);
}

// YOU DON'T NEED AND SHOULD NOT MODIFY main()!
int main() {
  int n, opt;
  int x;
  Node *u;
  scanf("%d", &n);
  for (int i = 1; i <= n; ++i) {
    scanf("%d %d", &opt, &x);
    switch (opt) {
    case 1:
      insert(x);
      break;
    case 2:
      u = find(x);
      printf("----------#%d: %d %d----------\n", i, opt, x);
      if (u == dummyptr)
        printf("Not found!\n");
      else
        printf("%d %d %d %d\n", u->val, u->parent->val, u->child[0]->val,
               u->child[1]->val);
      break;
    case 3:
      erase(x);
      break;
    case 4:
      printf("----------#%d: %d %d----------\n", i, opt, x);
      if (x < 1 or x > tree.root->size)
        printf("Invalid query!\n");
      else
        printf("%d\n", kth(x));
      break;
    case 5:
      printf("----------#%d: %d %d----------\n", i, opt, x);
      if (x < 1 or x > tree.root->size)
        printf("Invalid query!\n");
      else
        printf("%lld\n", kthSmallPairDistanceSum(x));
      break;
    case 6:
      printf("----------#%d: %d %d----------\n", i, opt, x);
      preorder(tree.root);
      break;
    }
  }
  return 0;
}
