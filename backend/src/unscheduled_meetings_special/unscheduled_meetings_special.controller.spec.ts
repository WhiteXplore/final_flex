import { Test, TestingModule } from '@nestjs/testing';
import { UnscheduledMeetingsSpecialController } from './unscheduled_meetings_special.controller';
import { UnscheduledMeetingsSpecialService } from './unscheduled_meetings_special.service';

describe('UnscheduledMeetingsSpecialController', () => {
  let controller: UnscheduledMeetingsSpecialController;

  beforeEach(async () => {
    const module: TestingModule = await Test.createTestingModule({
      controllers: [UnscheduledMeetingsSpecialController],
      providers: [UnscheduledMeetingsSpecialService],
    }).compile();

    controller = module.get<UnscheduledMeetingsSpecialController>(UnscheduledMeetingsSpecialController);
  });

  it('should be defined', () => {
    expect(controller).toBeDefined();
  });
});
