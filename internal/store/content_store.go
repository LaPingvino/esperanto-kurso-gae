package store

import (
	"context"
	"encoding/json"
	"fmt"
	"sort"
	"time"

	"cloud.google.com/go/datastore"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/tolerant"
	"github.com/LaPingvino/esperanto-kurso-gae/internal/model"
)

const contentKind = "ContentItem"

type contentEntity struct {
	Type        string    `datastore:"type"`
	ContentJSON []byte    `datastore:"content_json,noindex"`
	Tags        []string  `datastore:"tags"`
	Source      string    `datastore:"source"`
	AuthorID    string    `datastore:"author_id"`
	Status      string    `datastore:"status"`
	Rating      float64   `datastore:"rating"`
	RD          float64   `datastore:"rd"`
	Volatility  float64   `datastore:"volatility"`
	VoteScore   int       `datastore:"vote_score"`
	Version     int       `datastore:"version"`
	ImageURL    string    `datastore:"image_url,noindex"`
	SeriesSlug   string    `datastore:"series_slug"`
	SeriesOrder  int       `datastore:"series_order"`
	SeriesLabel  string    `datastore:"series_label,noindex"`
	SeriesParent string    `datastore:"series_parent"`
	CreatedAt   time.Time `datastore:"created_at"`
	UpdatedAt   time.Time `datastore:"updated_at"`

	unknown tolerant.Unknown
}

func contentToEntity(item *model.ContentItem) (*contentEntity, error) {
	b, err := json.Marshal(item.Content)
	if err != nil {
		return nil, err
	}
	return &contentEntity{
		Type:        item.Type,
		ContentJSON: b,
		Tags:        item.Tags,
		Source:      item.Source,
		AuthorID:    item.AuthorID,
		Status:      item.Status,
		Rating:      item.Rating,
		RD:          item.RD,
		Volatility:  item.Volatility,
		VoteScore:   item.VoteScore,
		Version:     item.Version,
		ImageURL:    item.ImageURL,
		SeriesSlug:   item.SeriesSlug,
		SeriesOrder:  item.SeriesOrder,
		SeriesLabel:  item.SeriesLabel,
		SeriesParent: item.SeriesParent,
		CreatedAt:   item.CreatedAt,
		UpdatedAt:   item.UpdatedAt,
		unknown:     item.Unknown,
	}, nil
}

func entityToContent(slug string, e *contentEntity) (*model.ContentItem, error) {
	item := &model.ContentItem{
		Slug:        slug,
		Type:        e.Type,
		Tags:        e.Tags,
		Source:      e.Source,
		AuthorID:    e.AuthorID,
		Status:      e.Status,
		Rating:      e.Rating,
		RD:          e.RD,
		Volatility:  e.Volatility,
		VoteScore:   e.VoteScore,
		Version:     e.Version,
		ImageURL:    e.ImageURL,
		SeriesSlug:   e.SeriesSlug,
		SeriesOrder:  e.SeriesOrder,
		SeriesLabel:  e.SeriesLabel,
		SeriesParent: e.SeriesParent,
		CreatedAt:   e.CreatedAt,
		UpdatedAt:   e.UpdatedAt,
		Unknown:     e.unknown,
	}
	if len(e.ContentJSON) > 0 {
		if err := json.Unmarshal(e.ContentJSON, &item.Content); err != nil {
			return nil, err
		}
	}
	return item, nil
}

type ContentStore struct {
	db    *datastore.Client
	cache contentCache
}

func NewContentStore(db *datastore.Client) *ContentStore {
	return &ContentStore{db: db}
}

func (s *ContentStore) contentKey(slug string) *datastore.Key {
	return datastore.NameKey(contentKind, slug, nil)
}

func (s *ContentStore) Create(ctx context.Context, item *model.ContentItem) error {
	now := time.Now()
	item.CreatedAt = now
	item.UpdatedAt = now
	e, err := contentToEntity(item)
	if err != nil {
		return fmt.Errorf("content_store: marshal: %w", err)
	}
	if _, err = s.db.Put(ctx, s.contentKey(item.Slug), e); err != nil {
		return err
	}
	s.bumpVersion(ctx)
	return nil
}

func (s *ContentStore) GetBySlug(ctx context.Context, slug string) (*model.ContentItem, error) {
	var e contentEntity
	if err := s.db.Get(ctx, s.contentKey(slug), &e); err != nil {
		if err == datastore.ErrNoSuchEntity {
			return nil, nil
		}
		return nil, fmt.Errorf("content_store: GetBySlug %s: %w", slug, err)
	}
	return entityToContent(slug, &e)
}

func (s *ContentStore) Update(ctx context.Context, item *model.ContentItem) error {
	item.UpdatedAt = time.Now()
	e, err := contentToEntity(item)
	if err != nil {
		return fmt.Errorf("content_store: marshal: %w", err)
	}
	if _, err = s.db.Put(ctx, s.contentKey(item.Slug), e); err != nil {
		return err
	}
	s.bumpVersion(ctx)
	return nil
}

// PatchContentFields updates content JSON, tags, source, status, type, image URL,
// and series fields of an existing item, preserving rating/RD/volatility/votes.
// If the item does not exist yet, it is created with the provided defaults.
func (s *ContentStore) PatchContentFields(ctx context.Context, item *model.ContentItem) error {
	key := s.contentKey(item.Slug)
	var existing contentEntity
	err := s.db.Get(ctx, key, &existing)
	if err != nil {
		// Not found — create fresh.
		return s.Create(ctx, item)
	}
	b, err := json.Marshal(item.Content)
	if err != nil {
		return fmt.Errorf("content_store: patch marshal: %w", err)
	}
	existing.ContentJSON  = b
	existing.Tags         = item.Tags
	existing.Source       = item.Source
	existing.Type         = item.Type
	if item.Status != "" {
		existing.Status = item.Status
	}
	existing.ImageURL     = item.ImageURL
	existing.SeriesSlug   = item.SeriesSlug
	existing.SeriesOrder  = item.SeriesOrder
	existing.SeriesLabel  = item.SeriesLabel
	existing.SeriesParent = item.SeriesParent
	existing.UpdatedAt    = time.Now()
	if _, err = s.db.Put(ctx, key, &existing); err != nil {
		return err
	}
	s.bumpVersion(ctx)
	return nil
}

// UpdateInTx reads an item and, in the same transaction, writes back what fn
// made of it: a check and a change no edit can come between. An error from
// fn writes nothing and is returned. The rating fields and the author are
// kept as read.
func (s *ContentStore) UpdateInTx(ctx context.Context, slug string, fn func(*model.ContentItem) error) error {
	key := s.contentKey(slug)
	_, err := s.db.RunInTransaction(ctx, func(tx *datastore.Transaction) error {
		var e contentEntity
		if err := tx.Get(key, &e); err != nil {
			return err
		}
		it, err := entityToContent(slug, &e)
		if err != nil {
			return err
		}
		if err := fn(it); err != nil {
			return err
		}
		ne, err := contentToEntity(it)
		if err != nil {
			return err
		}
		ne.Rating, ne.RD, ne.Volatility, ne.VoteScore, ne.AuthorID = e.Rating, e.RD, e.Volatility, e.VoteScore, e.AuthorID
		ne.CreatedAt, ne.UpdatedAt = e.CreatedAt, time.Now()
		_, err = tx.Put(key, ne)
		return err
	})
	if err == nil {
		s.bumpVersion(ctx)
	}
	return err
}

// UpdateDefinition writes text into content["definitions"]["lang"] for a vocab item.
func (s *ContentStore) UpdateDefinition(ctx context.Context, slug, lang, text string) error {
	key := s.contentKey(slug)
	_, err := s.db.RunInTransaction(ctx, func(tx *datastore.Transaction) error {
		var e contentEntity
		if err := tx.Get(key, &e); err != nil {
			return err
		}
		content := map[string]interface{}{}
		if len(e.ContentJSON) > 0 {
			if err := json.Unmarshal(e.ContentJSON, &content); err != nil {
				return err
			}
		}
		defs := map[string]interface{}{}
		if existing, ok := content["definitions"]; ok {
			if m, ok := existing.(map[string]interface{}); ok {
				defs = m
			}
		}
		defs[lang] = text
		content["definitions"] = defs
		b, err := json.Marshal(content)
		if err != nil {
			return err
		}
		e.ContentJSON = b
		e.UpdatedAt = time.Now()
		_, err = tx.Put(key, &e)
		return err
	})
	if err == nil {
		s.bumpVersion(ctx)
	}
	return err
}

func (s *ContentStore) ListByType(ctx context.Context, typ string, limit int) ([]*model.ContentItem, error) {
	return s.filterApproved(ctx, limit, func(it *model.ContentItem) bool { return it.Type == typ })
}

// ListByTypeAndRatingRange returns approved items of a given type within a rating range.
func (s *ContentStore) ListByTypeAndRatingRange(ctx context.Context, typ string, minR, maxR float64, limit int) ([]*model.ContentItem, error) {
	return s.filterApproved(ctx, limit, func(it *model.ContentItem) bool {
		return it.Type == typ && it.Rating >= minR && it.Rating <= maxR
	})
}

// ListBySeries returns all approved items in a series, sorted by series_order.
func (s *ContentStore) ListBySeries(ctx context.Context, seriesSlug string) ([]*model.ContentItem, error) {
	items, err := s.filterApproved(ctx, 0, func(it *model.ContentItem) bool { return it.SeriesSlug == seriesSlug })
	if err != nil {
		return nil, err
	}
	sort.SliceStable(items, func(i, j int) bool { return items[i].SeriesOrder < items[j].SeriesOrder })
	return items, nil
}

// ListBySeriesForAdmin returns all items (any status) in a series, sorted by series_order.
func (s *ContentStore) ListBySeriesForAdmin(ctx context.Context, seriesSlug string) ([]*model.ContentItem, error) {
	q := datastore.NewQuery(contentKind).
		FilterField("series_slug", "=", seriesSlug).
		Order("series_order")
	return s.runContentQuery(ctx, q)
}

// ListBySeriesParent returns approved items whose series_parent equals parentSlug.
// Used to show related series buttons on an exercise page.
func (s *ContentStore) ListBySeriesParent(ctx context.Context, parentSlug string) ([]*model.ContentItem, error) {
	return s.filterApproved(ctx, 0, func(it *model.ContentItem) bool { return it.SeriesParent == parentSlug })
}

// ListByTag returns approved items that have the given tag.
func (s *ContentStore) ListByTag(ctx context.Context, tag string, limit int) ([]*model.ContentItem, error) {
	return s.filterApproved(ctx, limit, func(it *model.ContentItem) bool { return hasTag(it, tag) })
}

// ListAllTags scans all approved items and returns a map of tag → count.
func (s *ContentStore) ListAllTags(ctx context.Context) (map[string]int, error) {
	items, err := s.ListApproved(ctx, 2000)
	if err != nil {
		return nil, err
	}
	counts := make(map[string]int)
	for _, it := range items {
		for _, tag := range it.Tags {
			counts[tag]++
		}
	}
	return counts, nil
}

func (s *ContentStore) Delete(ctx context.Context, slug string) error {
	if err := s.db.Delete(ctx, s.contentKey(slug)); err != nil {
		return err
	}
	s.bumpVersion(ctx)
	return nil
}

func (s *ContentStore) ListApproved(ctx context.Context, limit int) ([]*model.ContentItem, error) {
	return s.filterApproved(ctx, limit, nil)
}

func (s *ContentStore) ListByRatingRange(ctx context.Context, minR, maxR float64, limit int) ([]*model.ContentItem, error) {
	items, err := s.filterApproved(ctx, 0, func(it *model.ContentItem) bool {
		return it.Rating >= minR && it.Rating <= maxR
	})
	if err != nil {
		return nil, err
	}
	sort.SliceStable(items, func(i, j int) bool { return items[i].Rating < items[j].Rating })
	if limit > 0 && len(items) > limit {
		items = items[:limit]
	}
	return items, nil
}

// CountByStatus returns the number of ContentItems with the given status.
// Uses a keys-only query so no entity data is fetched.
func (s *ContentStore) CountByStatus(ctx context.Context, status string) (int, error) {
	q := datastore.NewQuery(contentKind).KeysOnly()
	if status != "" {
		q = q.FilterField("status", "=", status)
	}
	keys, err := s.db.GetAll(ctx, q, nil)
	if err != nil {
		return 0, fmt.Errorf("content_store: CountByStatus: %w", err)
	}
	return len(keys), nil
}

func (s *ContentStore) ListForAdmin(ctx context.Context, statusFilter string, limit int) ([]*model.ContentItem, error) {
	q := datastore.NewQuery(contentKind).Limit(limit)
	if statusFilter != "" {
		q = q.FilterField("status", "=", statusFilter)
	}
	return s.runContentQuery(ctx, q)
}

func (s *ContentStore) UpdateRating(ctx context.Context, slug string, rating, rd, volatility float64) error {
	key := s.contentKey(slug)
	_, err := s.db.RunInTransaction(ctx, func(tx *datastore.Transaction) error {
		var e contentEntity
		if err := tx.Get(key, &e); err != nil {
			return err
		}
		e.Rating = rating
		e.RD = rd
		e.Volatility = volatility
		e.UpdatedAt = time.Now()
		_, err := tx.Put(key, &e)
		return err
	})
	if err == nil {
		s.patchCachedRating(slug, rating, rd, volatility)
	}
	return err
}

// RenormalizeSeriesOrder loads all items in a series (any status), sorts them
// by their current series_order, and re-assigns 1, 2, 3... to remove gaps and
// duplicates. Items whose order is already correct are skipped.
func (s *ContentStore) RenormalizeSeriesOrder(ctx context.Context, seriesSlug string) error {
	items, err := s.ListBySeriesForAdmin(ctx, seriesSlug)
	if err != nil || len(items) == 0 {
		return err
	}
	// Already sorted by series_order from the query; re-assign sequentially.
	var keys []*datastore.Key
	var entities []*contentEntity
	for i, item := range items {
		want := i + 1
		if item.SeriesOrder == want {
			continue
		}
		item.SeriesOrder = want
		e, err := contentToEntity(item)
		if err != nil {
			continue
		}
		e.UpdatedAt = time.Now()
		keys = append(keys, s.contentKey(item.Slug))
		entities = append(entities, e)
	}
	if len(keys) == 0 {
		return nil
	}
	if _, err = s.db.PutMulti(ctx, keys, entities); err != nil {
		return err
	}
	s.bumpVersion(ctx)
	return nil
}

// SetSeriesParent updates only the series_parent field of a content item.
func (s *ContentStore) SetSeriesParent(ctx context.Context, slug, parent string) error {
	key := s.contentKey(slug)
	_, err := s.db.RunInTransaction(ctx, func(tx *datastore.Transaction) error {
		var e contentEntity
		if err := tx.Get(key, &e); err != nil {
			return err
		}
		e.SeriesParent = parent
		e.UpdatedAt = time.Now()
		_, err := tx.Put(key, &e)
		return err
	})
	if err == nil {
		s.bumpVersion(ctx)
	}
	return err
}

func (s *ContentStore) runContentQuery(ctx context.Context, q *datastore.Query) ([]*model.ContentItem, error) {
	var entities []contentEntity
	keys, err := s.db.GetAll(ctx, q, &entities)
	if err != nil {
		return nil, fmt.Errorf("content_store: query: %w", err)
	}
	items := make([]*model.ContentItem, 0, len(entities))
	for i, e := range entities {
		item, err := entityToContent(keys[i].Name, &e)
		if err != nil {
			return nil, err
		}
		items = append(items, item)
	}
	return items, nil
}
