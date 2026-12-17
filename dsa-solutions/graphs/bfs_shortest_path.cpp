/**
 * Problem: Shortest Path in Unweighted Graph (BFS)
 * Approach: Breadth-first search from source node using a queue and distance array.
 * Time Complexity:  O(V + E) — each vertex and edge is explored at most once.
 * Space Complexity: O(V) — queue and distance vector of size V.
 */
#include <iostream>
#include <queue>
#include <vector>

using namespace std;

vector<int> shortestPathBFS(int n, const vector<vector<int>>& adj, int src) {
    vector<int> dist(n, -1);
    queue<int> q;

    dist[src] = 0;
    q.push(src);

    while (!q.empty()) {
        int u = q.front();
        q.pop();

        for (int v : adj[u]) {
            if (dist[v] == -1) {
                dist[v] = dist[u] + 1;
                q.push(v);
            }
        }
    }
    return dist;
}

int main() {
    int n = 5;
    vector<vector<int>> adj(n);
    adj[0] = {1, 2};
    adj[1] = {0, 3};
    adj[2] = {0, 4};
    adj[3] = {1, 4};
    adj[4] = {2, 3};

    vector<int> dist = shortestPathBFS(n, adj, 0);
    for (int i = 0; i < n; ++i) {
        cout << "Node " << i << ": dist=" << dist[i] << "\n";
    }
    return 0;             
}
