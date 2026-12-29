import Foundation

struct Lipi {
    let base: URL
    let token: String
    enum Failure: Error { case invalidURL, http(Int) }
    struct Join: Decodable { let result: String; let sutras: [String] }
    struct Candidate: Decodable {
        let left, right, sutra: String
        let score: Double
        let dvivacana: Bool?
    }
    struct Analysis: Decodable { let word: String; let splits: [Candidate]; let count: Int }

    private func send(_ path: String, body: [String: Any]? = nil,
                      query: [URLQueryItem] = []) async throws -> Data {
        guard base.scheme == "https",
              var parts = URLComponents(url: base.appendingPathComponent("v1/" + path),
                                        resolvingAgainstBaseURL: false) else { throw Failure.invalidURL }
        if !query.isEmpty { parts.queryItems = query }
        // Form-style query parsers interpret a literal plus as a space.
        if let encoded = parts.percentEncodedQuery {
            parts.percentEncodedQuery = encoded.replacingOccurrences(of: "+", with: "%2B")
        }
        guard let url = parts.url else { throw Failure.invalidURL }
        var request = URLRequest(url: url, timeoutInterval: 15)
        request.setValue("Bearer " + token, forHTTPHeaderField: "Authorization")
        if let body = body {
            request.httpMethod = "POST"
            request.httpBody = try JSONSerialization.data(withJSONObject: body)
            request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        }
        let (data, response) = try await URLSession.shared.data(for: request)
        let status = (response as? HTTPURLResponse)?.statusCode ?? 0
        guard status == 200 else { throw Failure.http(status) }
        return data
    }

    func join(_ left: String, _ right: String, mode: String = "word",
              dvivacana: Bool = false) async throws -> Join {
        let data = try await send("sandhi/apply", body: ["left": left, "right": right,
                                                        "mode": mode, "dvivacana": dvivacana])
        return try JSONDecoder().decode(Join.self, from: data)
    }

    func split(_ word: String, topK: Int = 5) async throws -> Analysis {
        let data = try await send("sandhi/split", body: ["word": word, "top_k": topK])
        return try JSONDecoder().decode(Analysis.self, from: data)
    }

    struct Term: Decodable {
        let identifier, category, devanagari: String
        let codepoints: [String]
    }

    func terms(_ q: String = "", category: String = "", limit: Int = 0, offset: Int = 0) async throws -> [Term] {
        let data = try await send("terms", query: [URLQueryItem(name: "q", value: q),
                                                   URLQueryItem(name: "category", value: category),
                                                   URLQueryItem(name: "limit", value: String(limit)),
                                                   URLQueryItem(name: "offset", value: String(offset))])
        return try JSONDecoder().decode([Term].self, from: data)
    }

    func verify(_ text: String) async throws -> Data { try await send("verify", body: ["text": text]) }
    func tokenize(_ text: String) async throws -> Data { try await send("tokenize", body: ["text": text]) }
    func expand(_ start: String, marker: String) async throws -> Data {
        try await send("pratyahara", query: [URLQueryItem(name: "start", value: start),
                                            URLQueryItem(name: "it_marker", value: marker)])
    }
}
