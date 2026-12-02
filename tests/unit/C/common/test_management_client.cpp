#include <gtest/gtest.h>
#include <management_client.h>
#include <server_http.hpp>
#include <rapidjson/document.h>
#include <string>
#include <thread>
#include <mutex>
#include <future>

using namespace std;
using namespace rapidjson;

using HttpServer = SimpleWeb::Server<SimpleWeb::HTTP>;

/**
 * A stand-in for the core management API that records the path and
 * body of the last category item PUT and answers 200 OK
 */
class FakeCore {
public:
	FakeCore()
	{
		m_server.config.address = "127.0.0.1";
		m_server.config.port = 0;	// Any free port
		m_server.resource["^/fledge/service/category/.*$"]["PUT"] =
			[this](shared_ptr<HttpServer::Response> response,
			       shared_ptr<HttpServer::Request> request)
			{
				{
					lock_guard<mutex> guard(m_mutex);
					m_path = request->path;
					m_body = request->content.string();
				}
				*response << "HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}";
			};
		promise<unsigned short> started;
		m_thread = thread([this, &started]() {
			m_server.start([&started](unsigned short port) {
				started.set_value(port);
			});
		});
		m_port = started.get_future().get();
	}
	~FakeCore()
	{
		m_server.stop();
		m_thread.join();
	}
	unsigned short	port() const { return m_port; }
	string		path() { lock_guard<mutex> guard(m_mutex); return m_path; }
	string		body() { lock_guard<mutex> guard(m_mutex); return m_body; }

	/**
	 * Parse the recorded body as the core does and return the item value
	 *
	 * @param value	The decoded "value" member of the payload
	 * @return	True if the body is valid JSON with a string "value"
	 */
	bool		value(string& value)
	{
		Document doc;
		string payload = body();
		doc.Parse(payload.c_str());
		if (doc.HasParseError() || !doc.HasMember("value") || !doc["value"].IsString())
		{
			return false;
		}
		value = string(doc["value"].GetString(), doc["value"].GetStringLength());
		return true;
	}
private:
	HttpServer	m_server;
	thread		m_thread;
	unsigned short	m_port;
	mutex		m_mutex;
	string		m_path;
	string		m_body;
};

class TestSetCategoryItemStringValue : public ::testing::TestWithParam<const char *> {
};

// The value sent by setCategoryItemStringValue must be valid JSON that
// decodes to exactly the string given
TEST_P(TestSetCategoryItemStringValue, SendsTheValueGiven)
{
	FakeCore core;
	ManagementClient client("127.0.0.1", core.port());
	string given = GetParam();

	client.setCategoryItemStringValue("OMF", "PIWebAPIUserId", given);

	string decoded;
	ASSERT_TRUE(core.value(decoded)) << "Payload is not valid JSON: " << core.body();
	ASSERT_EQ(given, decoded);
	ASSERT_EQ("/fledge/service/category/OMF/PIWebAPIUserId", core.path());
}

INSTANTIATE_TEST_CASE_P(
	CategoryItemValues,
	TestSetCategoryItemStringValue,
	::testing::Values(
		"plain",
		"",
		R"(DOMAIN\jdoe)",
		R"(ns=2;s=[Prog]Global\Tag)",
		R"(C:\dir\new)",
		R"(\d+\.\d+)",
		R"(trailing\)",
		R"(say "hi")",
		R"(quote " and \ backslash)",
		"line1\nline2",
		"tab\tand\x01" "control",
		R"({"pipeline": []})"
	)
);

// setCategoryItemValue sends the value as given: existing callers escape it
// first, e.g. fledge-service-notification passes {\"pipeline\": []} and
// fledge-notify-setpoint calls StringEscapeQuotes, and must not be escaped twice
TEST(SetCategoryItemValue, SendsAnEscapedValueUnchanged)
{
	FakeCore core;
	ManagementClient client("127.0.0.1", core.port());

	client.setCategoryItemValue("notify", "pipeline", R"({\"pipeline\": []})");

	ASSERT_EQ(R"({ "value" : "{\"pipeline\": []}" })", core.body());
	string decoded;
	ASSERT_TRUE(core.value(decoded));
	ASSERT_EQ(R"({"pipeline": []})", decoded);
}

// The two setters agree once the caller of setCategoryItemValue has escaped
TEST(SetCategoryItemValue, MatchesStringValueWhenEscaped)
{
	FakeCore core;
	ManagementClient client("127.0.0.1", core.port());
	string given = R"(DOMAIN\jdoe "quoted")";

	client.setCategoryItemStringValue("OMF", "PIWebAPIUserId", given);
	string viaStringValue = core.body();
	client.setCategoryItemValue("OMF", "PIWebAPIUserId", JSONescape(given));

	ASSERT_EQ(viaStringValue, core.body());
}
