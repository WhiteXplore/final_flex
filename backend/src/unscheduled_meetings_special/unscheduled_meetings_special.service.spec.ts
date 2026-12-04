import { Test, TestingModule } from '@nestjs/testing';
import { UnscheduledMeetingsSpecialService } from './unscheduled_meetings_special.service';

describe('UnscheduledMeetingsSpecialService', () => {
  let service: UnscheduledMeetingsSpecialService;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      providers: [UnscheduledMeetingsSpecialService],
    }).compile();

    service = module.get<UnscheduledMeetingsSpecialService>(UnscheduledMeetingsSpecialService);
  });

  it('should be defined', () => {
    expect(service).toBeDefined();
  });
});
