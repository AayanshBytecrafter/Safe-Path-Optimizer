#define _USE_MATH_DEFINES
#include <iostream>
#include <vector>
#include <unordered_map>
#include <queue>
#include <algorithm>
#include <string>
#include <cfloat>
#include <cmath>

using namespace std;

struct Edge {
    int to;
    double distance;
    double safetyScore; 
};

struct Node {
    string name;
    double lat;
    double lon;
    vector<Edge> edges;
};

class Graph {
private:
    unordered_map<int, Node> nodes;
public:
    void addNode(int id, string name, double lat, double lon) {
        nodes[id] = {name, lat, lon, {}};
    }

    void addEdge(int from, int to, double distance, double safetyScore) {
        nodes[from].edges.push_back({to, distance, safetyScore});
        nodes[to].edges.push_back({from, distance, safetyScore}); // undirected
    }

    string getName(int id) {
        return nodes[id].name;
    }
    
    Node getNode(int id) {
        return nodes[id];
    }

    const vector<Edge>& getEdges(int id) {
        return nodes[id].edges;
    }

    vector<int> getAllNodes() {
        vector<int> ids;
        for (auto &kv : nodes) ids.push_back(kv.first);
        return ids;
    }
};

// Heuristic: Haversine distance formula (in km)
double heuristic(Graph &g, int a, int b) {
    Node nodeA = g.getNode(a);
    Node nodeB = g.getNode(b);
    
    double lat1 = nodeA.lat * M_PI / 180.0;
    double lon1 = nodeA.lon * M_PI / 180.0;
    double lat2 = nodeB.lat * M_PI / 180.0;
    double lon2 = nodeB.lon * M_PI / 180.0;

    double dlat = lat2 - lat1;
    double dlon = lon2 - lon1;

    double x = pow(sin(dlat / 2.0), 2) + cos(lat1) * cos(lat2) * pow(sin(dlon / 2.0), 2);
    double y = 2.0 * atan2(sqrt(x), sqrt(1.0 - x));

    return 6371.0 * y;
}

// A* Algorithm with Safe Path filtering
vector<int> aStarSafePath(Graph &g, int start, int goal, double minSafety) {
    unordered_map<int, double> gScore;
    unordered_map<int, double> fScore;
    unordered_map<int, int> cameFrom;

    for (int node : g.getAllNodes()) {
        gScore[node] = DBL_MAX;
        fScore[node] = DBL_MAX;
    }

    gScore[start] = 0;
    fScore[start] = heuristic(g, start, goal);

    auto cmp = [&](int left, int right) { return fScore[left] > fScore[right]; };
    priority_queue<int, vector<int>, decltype(cmp)> openSet(cmp);
    openSet.push(start);

    while (!openSet.empty()) {
        int current = openSet.top();
        openSet.pop();

        if (current == goal) {
            vector<int> path;
            while (cameFrom.find(current) != cameFrom.end()) {
                path.push_back(current);
                current = cameFrom[current];
            }
            path.push_back(start);
            reverse(path.begin(), path.end());
            return path;
        }

        for (auto &edge : g.getEdges(current)) {
            if (edge.safetyScore < minSafety) continue; // skip unsafe roads

            double tentative_gScore = gScore[current] + edge.distance;
            if (tentative_gScore < gScore[edge.to]) {
                cameFrom[edge.to] = current;
                gScore[edge.to] = tentative_gScore;
                fScore[edge.to] = tentative_gScore + heuristic(g, edge.to, goal);
                openSet.push(edge.to);
            }
        }
    }

    return {}; // no path found
}

// Utility: print path
void printPath(Graph &g, vector<int> path) {
    if (path.empty()) {
        cout << "No safe path found!" << endl;
        return;
    }
    cout << "Path found: ";
    for (int i = 0; i < path.size(); i++) {
        cout << g.getName(path[i]);
        if (i != path.size() - 1) cout << " -> ";
    }
    cout << endl;
}

int main() {
    int N, E;
    cin >> N; // number of places

    Graph city;
    for (int i = 0; i < N; i++) {
        int id;
        double lat, lon;
        string name;
        cin >> id >> lat >> lon;
        cin.ignore();
        getline(cin, name);
        city.addNode(id, name, lat, lon);
    }

    cin >> E; // number of roads
    for (int i = 0; i < E; i++) {
        int from, to;
        double dist, safety;
        cin >> from >> to >> dist >> safety;
        city.addEdge(from, to, dist, safety);
    }

    int start, goal;
    double minSafety;
    cin >> start >> goal >> minSafety;

    vector<int> path = aStarSafePath(city, start, goal, minSafety);

    if (path.empty()) {
        double relaxed = minSafety;
        while (relaxed > 0.0 && path.empty()) {
            relaxed -= 0.1;
            path = aStarSafePath(city, start, goal, relaxed);
        }
        if (!path.empty()) {
            cout << "No path found with safety " << minSafety << endl;
            cout << "Indirect path found with safety " << relaxed << endl;
        }
    }

    printPath(city, path);
    return 0;
}
