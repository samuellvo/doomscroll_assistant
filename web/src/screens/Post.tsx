import { askAboutPost } from "../ask";
import { AskClaude, Empty, InsightItem, PageHeader, Section, ToolRow } from "../components";
import { formatDate, type Vault } from "../data";

export function Post({ vault, id }: { vault: Vault; id: string }) {
  const post = vault.postsById.get(id);
  if (!post) return <Empty>That post isn't in the vault.</Empty>;
  const insights = post.insights.map((i) => vault.insightsById.get(i)).filter((i) => i !== undefined);

  return (
    <>
      <PageHeader
        title={post.title}
        subtitle={`${post.label} · ${post.author} · saved ${formatDate(post.saved)}`}
        back={{ label: "Back" }}
      />
      {post.note && (
        <p className="callout">
          <span className="label">Why I saved it</span> {post.note}
        </p>
      )}
      <a className="button" href={post.url} target="_blank" rel="noreferrer">
        Open in {post.platformLabel}
      </a>
      <AskClaude href={askAboutPost(vault, post)} label={`Ask Claude about this ${post.kind === "carousel" ? "slideshow" : "post"}`} />
      <Section title="Summary">
        <p className="prose">{post.summary}</p>
      </Section>
      {insights.length > 0 && (
        <Section title="Insights">
          <ul className="list">
            {insights.map((i) => (
              <InsightItem key={i.id} insight={i} vault={vault} showTopic />
            ))}
          </ul>
        </Section>
      )}
      {post.tools.length > 0 && (
        <Section title="Tools mentioned">
          <div className="rows">
            {post.tools.map((t) => (
              <ToolRow key={t} id={t} vault={vault} />
            ))}
          </div>
        </Section>
      )}
      <details className="transcript">
        <summary>{post.kind === "video" ? "Transcript" : "Text from the post"}</summary>
        <p className="prose">{post.transcript}</p>
      </details>
    </>
  );
}
