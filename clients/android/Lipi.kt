import okhttp3.ResponseBody
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Query

// Retrofit with GsonConverterFactory. Set the bearer header in an OkHttp interceptor.
data class LipiText(val text: String)
data class LipiWords(val left: String, val right: String, val mode: String = "word",
                     val dvivacana: Boolean = false)
data class LipiSplit(val word: String, val top_k: Int = 5)
data class LipiJoin(val result: String, val sutras: List<String>)
data class LipiCandidate(val left: String, val right: String, val sutra: String,
                         val score: Double, val dvivacana: Boolean = false)
data class LipiAnalysis(val word: String, val splits: List<LipiCandidate>, val count: Int)

data class LipiTerm(val identifier: String, val category: String, val devanagari: String,
                    val codepoints: List<String>)

interface Lipi {
    @GET("v1/terms") suspend fun terms(@Query("q") q: String = "",
        @Query("category") category: String = "",
        @Query("limit") limit: Int = 0, @Query("offset") offset: Int = 0): List<LipiTerm>
    @POST("v1/sandhi/apply") suspend fun join(@Body words: LipiWords): LipiJoin
    @POST("v1/sandhi/split") suspend fun split(@Body request: LipiSplit): LipiAnalysis
    @POST("v1/verify") suspend fun verify(@Body request: LipiText): ResponseBody
    @POST("v1/tokenize") suspend fun tokenize(@Body request: LipiText): ResponseBody
    @GET("v1/pratyahara") suspend fun expand(@Query("start") start: String,
        @Query("it_marker") marker: String): ResponseBody
}
